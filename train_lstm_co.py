import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from sklearn.model_selection import train_test_split
import numpy as np
import os
import matplotlib.pyplot as plt

# --- Configuration (Cho Ethylene-CO) ---
PROCESSED_DATA_DIR = 'processed_data'
MODELS_DIR = 'models'
EVALUATION_DIR = 'evaluation' # Thư mục lưu ảnh
INPUT_X_FILE = os.path.join(PROCESSED_DATA_DIR, 'X_co_lstm.npy')
INPUT_Y_FILE = os.path.join(PROCESSED_DATA_DIR, 'y_co_lstm.npy')
OUTPUT_MODEL_FILE = os.path.join(MODELS_DIR, 'lstm_co_model.h5') # Đổi tên model
TRAINING_HISTORY_PLOT = os.path.join(EVALUATION_DIR, 'lstm_co_training_history.png') # Đổi tên ảnh

# Tỷ lệ chia dữ liệu
TEST_SPLIT = 0.2 # Giữ lại 20% cho test cuối cùng
VALIDATION_SPLIT = 0.2 # Dùng 20% của phần còn lại (80%) cho validation
RANDOM_STATE = 42
EPOCHS = 50 # Có thể giảm nếu hội tụ nhanh trên dữ liệu nhỏ
BATCH_SIZE = 32
EARLY_STOPPING_PATIENCE = 10 # Có thể giảm patience
# ------------------------------------------

# --- Model Definition --- (Giữ nguyên hoặc điều chỉnh nếu cần)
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
    os.makedirs(EVALUATION_DIR, exist_ok=True)

    print("Đang tải dữ liệu chuỗi LSTM...")
    if not os.path.exists(INPUT_X_FILE) or not os.path.exists(INPUT_Y_FILE):
        print(f"Lỗi: Không tìm thấy file chuỗi tại {INPUT_X_FILE} hoặc {INPUT_Y_FILE}")
        print("Vui lòng chạy 'create_lstm_sequences_co.py' trước.")
        exit()

    try:
        X = np.load(INPUT_X_FILE)
        y = np.load(INPUT_Y_FILE)
        print(f"Dữ liệu đã tải: X shape {X.shape}, y shape {y.shape}")
        if X.shape[0] == 0:
             print("Lỗi: Dữ liệu chuỗi rỗng.")
             exit()
    except Exception as e:
        print(f"Lỗi khi tải file .npy: {e}")
        exit()


    # Chia dữ liệu thành tập huấn luyện (+validation) và tập kiểm thử
    print("Đang chia dữ liệu thành tập huấn luyện và kiểm thử...")
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=TEST_SPLIT, random_state=RANDOM_STATE
    )

    # Chia tập huấn luyện thành huấn luyện và validation
    print("Đang chia tập huấn luyện thành huấn luyện và validation...")
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val, test_size=VALIDATION_SPLIT, random_state=RANDOM_STATE # Chia từ phần train_val
    )

    print(f"Kích thước tập huấn luyện: {X_train.shape[0]}")
    print(f"Kích thước tập validation: {X_val.shape[0]}")
    print(f"Kích thước tập kiểm thử: {X_test.shape[0]}")

    if X_train.shape[0] == 0:
        print("Lỗi: Không có dữ liệu huấn luyện sau khi chia.")
        exit()

    input_shape = (X_train.shape[1], X_train.shape[2])
    print(f"Kích thước đầu vào cho LSTM: {input_shape}")

    model = create_lstm_model(input_shape)
    model.summary()

    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=EARLY_STOPPING_PATIENCE,
        restore_best_weights=True
    )
    print(f"Sử dụng Early Stopping với patience {EARLY_STOPPING_PATIENCE} trên 'val_loss'.")

    print(f"Bắt đầu huấn luyện mô hình...")
    history = model.fit(
        X_train, y_train, # Huấn luyện trên tập train
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        validation_data=(X_val, y_val), # Đánh giá trên tập validation
        callbacks=[early_stopping],
        verbose=1
    )
    print("Huấn luyện mô hình hoàn tất.")

    # Đánh giá trên tập Test cuối cùng
    print("Đang đánh giá mô hình trên tập kiểm thử...")
    loss, mae = model.evaluate(X_test, y_test, verbose=0)
    print(f"Test Loss (MSE): {loss:.6f}")
    print(f"Test Mean Absolute Error (MAE): {mae:.6f}")

    # Vẽ biểu đồ lịch sử huấn luyện
    print("Đang tạo biểu đồ lịch sử huấn luyện...")
    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Model Loss (Ethylene-CO)')
    plt.ylabel('Loss (MSE)')
    plt.xlabel('Epoch')
    plt.legend(loc='upper right')
    plt.subplot(1, 2, 2)
    plt.plot(history.history['mae'], label='Train MAE')
    plt.plot(history.history['val_mae'], label='Validation MAE')
    plt.title('Model MAE (Ethylene-CO)')
    plt.ylabel('MAE')
    plt.xlabel('Epoch')
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(TRAINING_HISTORY_PLOT)
    plt.close()
    print(f"Biểu đồ lịch sử huấn luyện đã lưu vào {TRAINING_HISTORY_PLOT}")

    # Lưu mô hình
    print(f"Đang lưu mô hình LSTM đã huấn luyện vào: {OUTPUT_MODEL_FILE}")
    model.save(OUTPUT_MODEL_FILE)

    print("\nHuấn luyện và đánh giá LSTM cho Ethylene-CO hoàn tất.")
