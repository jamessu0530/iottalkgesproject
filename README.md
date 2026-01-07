# IoTtalk 手勢控制專案 - Logistic Regression

使用邏輯迴歸進行手勢識別，透過 IoTtalk 平台控制燈泡的專案。

- **畫圓圈 (Circle)** → 標籤 1 → 燈泡最亮 (100)
- **畫叉 (Cross)** → 標籤 0 → 燈泡關閉 (0)

## 程式架構

```mermaid
graph TD
    A[circle.csv<br/>cross.csv<br/>原始感測資料] --> B[combine_csv.py<br/>資料前處理]
    B --> C[combinedData.csv<br/>訓練用格式]
    C --> D[train.py<br/>訓練模型]
    D --> E[Logistic_regression_model.pkl<br/>scaler.pkl<br/>訓練好的模型]
    E --> F[SA.py<br/>手勢識別邏輯]
    F --> G[DAI.py<br/>IoTtalk 介面]
    G --> H[燈泡控制]
```

## 檔案說明

### 核心程式

- **`combine_csv.py`**: 資料前處理
  - 將每 10 筆原始資料合併成一個手勢片段（60 個值）
  - 加上標籤（circle=1, cross=0）
  - 產生 `combinedData.csv`

- **`train.py`**: 模型訓練
  - 讀取 `combinedData.csv`
  - 使用 Logistic Regression 訓練模型
  - 儲存模型和 scaler

- **`SA.py`**: 手勢識別與控制
  - 載入模型進行手勢識別
  - 接收感測資料並預測手勢
  - 控制燈泡狀態
  - **內建錄製功能**：可錄製自己的手勢資料

- **`DAI.py`**: IoTtalk 裝置介面
  - 連接 IoTtalk 平台
  - 處理 MQTT 通訊
  - 呼叫 `SA.py` 中的函數

- **`record_gesture.py`**: 手勢資料錄製工具（可選）
  - 獨立的錄製工具，可選擇要錄製的手勢類型
  - 連接到 IoTtalk 並自動收集感測資料
  - 資料儲存為 CSV 檔案

### 資料檔案

- **`circle.csv`** / **`cross.csv`**: 原始感測資料（每行 6 個值：3 軸加速度 + 3 軸陀螺儀）
- **`combinedData.csv`**: 處理後的訓練資料（每列 60 個特徵 + 1 個標籤）
- **`Logistic_regression_model.pkl`**: 訓練好的模型
- **`scaler.pkl`**: 資料標準化器

## 快速開始

### 環境設定

```bash
# 建立虛擬環境
python3 -m venv .venv
source .venv/bin/activate

# 安裝套件
pip install pandas numpy matplotlib seaborn scikit-learn requests paho-mqtt
```

### 執行流程

```bash
# 1. 資料前處理（第一次或更新資料後）
python combine_csv.py

# 2. 訓練模型（第一次或更新資料後）
python train.py

# 3. 執行手勢控制
python DAI.py
```

## 主要改進項目

### 1. 資料標準化與類別權重平衡

**問題**：CROSS 和 CIRCLE 的數值範圍差異大，導致 CROSS 識別準確度低

**解決方案**：
- 使用 `StandardScaler` 標準化資料
- 使用 `class_weight='balanced'` 自動平衡類別權重
- 調整模型參數（`max_iter=2000`, `C=1.0`, `solver='lbfgs'`）

**效果**：大幅提升 CROSS 識別準確度

### 2. 動作檢測機制

**問題**：手機靜止時也會被誤判為手勢

**解決方案**：
- 計算加速度和角速度的標準差
- 設定閾值（加速度 < 2.0 且角速度 < 10.0）判斷為無動作
- 無動作時不進行手勢識別，保持燈泡原狀態

**效果**：避免靜止時誤判

### 3. 手勢資料錄製功能

**問題**：每個人的手勢風格不同，使用老師提供的訓練資料準確度低

**解決方案**：
- 在 `SA.py` 中內建錄製功能
- 設定 `RECORDING_MODE = True` 和 `RECORDING_GESTURE = 'CROSS'` 或 `'CIRCLE'`
- 執行 `DAI.py` 自動錄製手勢資料
- 資料自動儲存為 `cross_recorded_*.csv` 或 `circle_recorded_*.csv`

**使用流程**：
1. 啟用錄製模式 → 執行 `DAI.py` → 做手勢 → 按 `Ctrl+C` 停止
2. 替換訓練資料：`cp cross_recorded_*.csv cross.csv`
3. 重新訓練：`rm combinedData.csv && python combine_csv.py && python train.py`

**效果**：使用自己的手勢資料訓練，準確度大幅提升

### 4. 改進輸出訊息

**改動前**：只顯示 "ON" 或 "OFF"

**改動後**：顯示詳細的識別結果
```
==================================================
Gesture Detection Result:
  Prediction: 1
  Detected: CIRCLE (畫圓圈)
  Action: ON - Light = 100 (最亮)
==================================================
```

**效果**：更容易確認程式是否正確識別手勢，方便除錯

### 5. 設備 ID 自動化

**問題**：固定設備 ID 可能與他人衝突

**解決方案**：
- 將 `device_id` 設為 `None`
- 自動使用 MAC 地址作為設備 ID

**效果**：避免設備 ID 衝突問題

## 錄製自己的手勢資料

如果模型對你的手勢識別準確度低，建議錄製自己的手勢資料：

1. **啟用錄製**：在 `SA.py` 中設定
   ```python
   RECORDING_MODE = True
   RECORDING_GESTURE = 'CROSS'  # 或 'CIRCLE'
   ```

2. **執行錄製**：`python DAI.py`，做手勢，按 `Ctrl+C` 停止

3. **替換資料**：
   ```bash
   cp cross_recorded_*.csv cross.csv
   cp circle_recorded_*.csv circle.csv
   ```

4. **重新訓練**：
   ```bash
   rm combinedData.csv
   python combine_csv.py
   python train.py
   ```

5. **關閉錄製**：在 `SA.py` 中設定 `RECORDING_MODE = False`

## 注意事項

- 執行 `DAI.py` 前必須先有 `Logistic_regression_model.pkl` 和 `scaler.pkl`
- 更新訓練資料後需要重新執行 `combine_csv.py` 和 `train.py`
- 手勢識別需要收集 10 筆感測資料才會進行一次判斷
- 錄製完成後記得關閉錄製模式

---

**最後更新：** 2026-01-08
