import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.utils import Sequence # Thêm import này
from sklearn.model_selection import train_test_split
import numpy as np
import os
import math # Thêm import này
import matplotlib.pyplot as plt

# --- Configuration (Cho Ethylene-Methane - Generator) ---
PROCESSED_DATA_DIR = 'processed_data'
MODELS_DIR = 'models'
# Đường dẫn đến file .npy của Ethylene-Methane
INPUT_X_FILE = os.path.join(PROCESSED_DATA_DIR, 'X_eth_lstm.npy')
INPUT_Y_FILE = os.path.join(PROCESSED_DATA_DIR, 'y_eth_lstm.npy')
# Đổi tên file model đầu ra
OUTPUT_MODEL_FILE = os.path.join(MODELS_DIR, 'lstm_eth_model_gen.h5') # Thêm _gen để phân biệt
# Đổi tên file ảnh đầu ra
TRAINING_HISTORY_PLOT = os.path.join(PROCESSED_DATA_DIR, 'lstm_eth_training_history_gen.png')
PREDICTION_PLOT = os.path.join(PROCESSED_DATA_DIR, 'lstm_eth_prediction_comparison_gen.png')

# Tỷ lệ dữ liệu validation và test (tính trên tổng số index)
VALIDATION_SPLIT = 0.15 # Ví dụ: 15% cho validation
TEST_SPLIT = 0.15       # Ví dụ: 15% cho test (còn lại là train)
RANDOM_STATE = 42
EPOCHS = 50
# Thử tăng BATCH_SIZE để xem có cải thiện tốc độ không
# Các giá trị có thể thử: 64, 128, 256. Theo dõi RAM khi tăng.
BATCH_SIZE = 64 # Tăng từ 32 lên 64 (hoặc giá trị khác bạn muốn thử)
EARLY_STOPPING_PATIENCE = 50

# Cấu hình cho model.fit() workers (TẠM THỜI BỎ ĐI ĐỂ SỬA LỖI)
# FIT_WORKERS = 1
# USE_MULTIPROCESSING = False
# ------------------------------------------------------

# --- Data Generator Class ---
class NpySequenceGenerator(Sequence):
    """
    Data generator để đọc dữ liệu theo batch từ file .npy lớn.
    Sử dụng np.load với mmap_mode='r' để không tải hết vào RAM.
    """
    def __init__(self, x_path, y_path, indices, batch_size, shuffle_on_epoch_end=True): # Thêm shuffle
        self.x_path = x_path
        self.y_path = y_path
        self.indices = indices.copy() # Tạo bản sao để shuffle không ảnh hưởng bên ngoài
        self.batch_size = batch_size
        self.shuffle_on_epoch_end = shuffle_on_epoch_end
        # Mở file .npy ở chế độ memory-map để không tải hết vào RAM
        # Các file này sẽ được giữ mở trong suốt thời gian tồn tại của generator
        self.x = np.load(self.x_path, mmap_mode='r')
        self.y = np.load(self.y_path, mmap_mode='r')
        self.data_len = len(self.indices)
        print(f"Generator initialized for {self.data_len} samples with batch_size {self.batch_size}.")
        if self.shuffle_on_epoch_end:
            self.on_epoch_end() # Shuffle lần đầu

    def __len__(self):
        # Số lượng batch mỗi epoch
        return math.ceil(self.data_len / self.batch_size)

    def __getitem__(self, idx):
        # Lấy các index cho batch hiện tại
        # Tạo một slice các indices cho batch này
        current_batch_indices = self.indices[idx * self.batch_size : (idx + 1) * self.batch_size]
        # Lấy dữ liệu từ file .npy bằng các index này
        batch_x = self.x[current_batch_indices]
        batch_y = self.y[current_batch_indices]
        return np.array(batch_x), np.array(batch_y)

    def on_epoch_end(self):
        # Xáo trộn indices vào cuối mỗi epoch nếu được yêu cầu
        if self.shuffle_on_epoch_end:
            np.random.shuffle(self.indices)
            print("Indices shuffled for the next epoch.")

# --- Model Definition --- (Giữ nguyên)
def create_lstm_model(input_shape, output_size=1):
    print("Đang tạo mô hình LSTM...")
    model = Sequential([
        LSTM(64, activation='relu', return_sequences=True, input_shape=input_shape),
        BatchNormalization(),
        Dropout(0.2),
        LSTM(32, activation='relu'),
        BatchNormalization(),
        Dropout(0.2),
        Dense(output_size)
    ])
    model.compile(optimizer='adam', loss='mse', metrics=['mae'])
    print("Biên dịch mô hình thành công.")
    return model

# --- Main Execution ---
if __name__ == "__main__":
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)

    print("Kiểm tra file dữ liệu chuỗi LSTM...")
    if not os.path.exists(INPUT_X_FILE) or not os.path.exists(INPUT_Y_FILE):
        print(f"Lỗi: Không tìm thấy file chuỗi tại {INPUT_X_FILE} hoặc {INPUT_Y_FILE}")
        print("Vui lòng chạy script tạo chuỗi trước.")
        exit()

    try:
        y_mmap_check = np.load(INPUT_Y_FILE, mmap_mode='r')
        total_samples = len(y_mmap_check)
        del y_mmap_check
        print(f"Tổng số mẫu dữ liệu: {total_samples}")
        if total_samples == 0:
             print("Lỗi: File y.npy không có dữ liệu.")
             exit()
    except Exception as e:
        print(f"Lỗi khi đọc shape từ {INPUT_Y_FILE}: {e}")
        exit()

    all_indices = np.arange(total_samples)
    np.random.seed(RANDOM_STATE)
    np.random.shuffle(all_indices)

    test_idx_end = int(total_samples * TEST_SPLIT)
    val_idx_end = test_idx_end + int(total_samples * VALIDATION_SPLIT)

    test_indices = all_indices[:test_idx_end]
    val_indices = all_indices[test_idx_end:val_idx_end]
    train_indices = all_indices[val_idx_end:]

    print(f"Kích thước tập huấn luyện (indices): {len(train_indices)}")
    print(f"Kích thước tập validation (indices): {len(val_indices)}")
    print(f"Kích thước tập kiểm thử (indices): {len(test_indices)}")

    print("\nKhởi tạo Data Generators...")
    # Shuffle train_indices mỗi epoch, không cần shuffle val_indices và test_indices
    train_generator = NpySequenceGenerator(INPUT_X_FILE, INPUT_Y_FILE, train_indices, BATCH_SIZE, shuffle_on_epoch_end=True)
    val_generator = NpySequenceGenerator(INPUT_X_FILE, INPUT_Y_FILE, val_indices, BATCH_SIZE, shuffle_on_epoch_end=False)
    test_generator = NpySequenceGenerator(INPUT_X_FILE, INPUT_Y_FILE, test_indices, BATCH_SIZE, shuffle_on_epoch_end=False)

    try:
        x_mmap_shape_check = np.load(INPUT_X_FILE, mmap_mode='r')
        input_shape = x_mmap_shape_check.shape[1:]
        del x_mmap_shape_check
        print(f"Kích thước đầu vào cho LSTM: {input_shape}")
    except Exception as e:
        print(f"Lỗi khi đọc shape từ {INPUT_X_FILE}: {e}")
        exit()

    model = create_lstm_model(input_shape)
    model.summary()

    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=EARLY_STOPPING_PATIENCE,
        restore_best_weights=True
    )
    print(f"Sử dụng Early Stopping với patience {EARLY_STOPPING_PATIENCE} trên 'val_loss'.")

    print(f"Bắt đầu huấn luyện mô hình với BATCH_SIZE={BATCH_SIZE}...")
    history = model.fit(
        train_generator,
        epochs=EPOCHS,
        validation_data=val_generator,
        callbacks=[early_stopping],
        verbose=1
        # Đã loại bỏ: workers=FIT_WORKERS,
        # Đã loại bỏ: use_multiprocessing=USE_MULTIPROCESSING
    )
    print("Huấn luyện mô hình hoàn tất.")

    print("Đang đánh giá mô hình trên tập kiểm thử...")
    loss, mae = model.evaluate(
        test_generator,
        verbose=0
        # Đã loại bỏ: workers=FIT_WORKERS, use_multiprocessing=USE_MULTIPROCESSING
    )
    print(f"Test Loss (MSE): {loss:.4f}")
    print(f"Test Mean Absolute Error (MAE): {mae:.4f}")

    print("Đang tạo biểu đồ lịch sử huấn luyện...")
    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Model Loss (Ethylene-Methane - Generator)')
    plt.ylabel('Loss (MSE)')
    plt.xlabel('Epoch')
    plt.legend(loc='upper right')
    plt.subplot(1, 2, 2)
    plt.plot(history.history['mae'], label='Train MAE')
    plt.plot(history.history['val_mae'], label='Validation MAE')
    plt.title('Model MAE (Ethylene-Methane - Generator)')
    plt.ylabel('MAE')
    plt.xlabel('Epoch')
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(TRAINING_HISTORY_PLOT)
    plt.close()
    print(f"Biểu đồ lịch sử huấn luyện đã lưu vào {TRAINING_HISTORY_PLOT}")

    print("Đang tạo biểu đồ so sánh dự đoán (sử dụng vài batch)...")
    num_batches_to_plot = 5
    X_test_sample, y_test_sample = [], []
    for i in range(min(num_batches_to_plot, len(test_generator))):
         batch_x, batch_y = test_generator[i]
         X_test_sample.append(batch_x)
         y_test_sample.append(batch_y)

    if X_test_sample:
        X_test_sample = np.concatenate(X_test_sample, axis=0)
        y_test_sample = np.concatenate(y_test_sample, axis=0)
        y_pred_sample = model.predict(X_test_sample)

        plt.figure(figsize=(12, 6))
        plt.plot(y_test_sample[:100], label='Actual Values', marker='.')
        plt.plot(y_pred_sample[:100], label='Predicted Values', marker='x', linestyle='--')
        plt.title('Actual vs Predicted Values (Ethylene-Methane - Sample)')
        plt.xlabel('Sample Index')
        plt.ylabel('Scaled Value (Methane or Ethylene)')
        plt.legend()
        plt.grid(True)
        plt.savefig(PREDICTION_PLOT)
        plt.close()
        print(f"Biểu đồ dự đoán (mẫu) đã lưu vào {PREDICTION_PLOT}")
    else:
        print("Không có dữ liệu kiểm thử để vẽ biểu đồ dự đoán.")

    print(f"Đang lưu mô hình LSTM đã huấn luyện vào: {OUTPUT_MODEL_FILE}")
    model.save(OUTPUT_MODEL_FILE)

    print("\nHuấn luyện và đánh giá LSTM hoàn tất thành công.")


