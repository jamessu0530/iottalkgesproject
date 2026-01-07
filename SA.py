import csv
import pandas as pd
import numpy as np
import pickle
from datetime import datetime


ServerURL = 'https://class.iottalk.tw' #For example: 'https://DomainName'
MQTT_broker = 'iot.iottalk.tw' # MQTT Broker address, for example: 'DomainName' or None = no MQTT support
MQTT_port = 8883
MQTT_encryption = True
MQTT_User = 'iottalk'
MQTT_PW = 'iottalk2023'

device_model = 'Dummy_Device'
IDF_list = ['Dummy_Sensor']
ODF_list = ['Dummy_Control']
device_id = None #if None, device_id = MAC address (自動使用 MAC 地址，避免衝突)
device_name = 'Server'
exec_interval = 1  # IDF/ODF interval


def on_register(r):
    print(f'Device name: {r["d_name"]}')

count=1
oneData=[]
datalist=[]
light = 50
dictwriter_count=1
def Dummy_Sensor():
    global light

    return light




model_pkl_file = 'Logistic_regression_model.pkl'
with open(model_pkl_file, 'rb') as file:  
    model = pickle.load(file)
file.close()

# 載入 scaler（如果存在，用於資料標準化）
scaler = None
scaler_file = 'scaler.pkl'
try:
    with open(scaler_file, 'rb') as file:
        scaler = pickle.load(file)
    file.close()
    print(f"Scaler loaded from {scaler_file}")
except FileNotFoundError:
    print(f"Warning: {scaler_file} not found. Using model without scaling.")
 
def prediction(inputData):
    # 如果有 scaler，先標準化資料
    if scaler is not None:
        inputData_scaled = scaler.transform(inputData)
        print(f"[DEBUG] Data scaled. Original range: [{inputData.values.min():.2f}, {inputData.values.max():.2f}]")
        print(f"[DEBUG] Scaled range: [{inputData_scaled.min():.2f}, {inputData_scaled.max():.2f}]")
    else:
        inputData_scaled = inputData
    
    # 預測結果
    result = model.predict(inputData_scaled)
    
    # 預測機率（用於除錯）
    if hasattr(model, 'predict_proba'):
        proba = model.predict_proba(inputData_scaled)[0]
        print(f"[DEBUG] Prediction probabilities: CROSS (0) = {proba[0]:.4f}, CIRCLE (1) = {proba[1]:.4f}")
        print(f"[DEBUG] Model confidence: {max(proba):.2%}")
    
    return result

# 資料錄製模式開關
RECORDING_MODE = False  # 設為 True 啟用資料錄製（錄製完成後記得改回 False）
RECORDING_GESTURE = 'CIRCLE'  # 錄製的手勢類型：'CROSS' 或 'CIRCLE'
RECORDING_FILE = None  # 錄製檔案名稱（自動設定）

def Dummy_Control(data):

    # ''' **** Data collection start ***** '''
    global RECORDING_MODE, RECORDING_GESTURE, RECORDING_FILE, dictwriter_count
    
    # 如果啟用錄製模式，儲存資料
    if RECORDING_MODE:
        if RECORDING_FILE is None:
            # 自動設定檔案名稱
            RECORDING_FILE = f"{RECORDING_GESTURE.lower()}_recorded_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            # 建立檔案並寫入標題（如果檔案不存在）
            with open(RECORDING_FILE, 'w', newline='') as file:
                pass  # 只建立檔案，不寫標題（因為格式是純數值）
            print(f"[RECORDING] 開始錄製 {RECORDING_GESTURE} 手勢資料到 {RECORDING_FILE}")
        
        # 寫入資料
        try:
            sensor_data = None
            if isinstance(data, list) and len(data) >= 6:
                sensor_data = data[:6]
            elif isinstance(data, list) and len(data) > 0 and isinstance(data[0], list) and len(data[0]) >= 6:
                sensor_data = data[0][:6]
            
            if sensor_data:
                with open(RECORDING_FILE, 'a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(sensor_data)
                dictwriter_count += 1
                if dictwriter_count % 10 == 0:
                    print(f"[RECORDING] 已錄製 {dictwriter_count} 筆資料...", end='\r')
        except Exception as e:
            print(f"[RECORDING ERROR] {e}")

    # with open('test.csv','a',newline='') as file:
    #     writer=csv.DictWriter(file,['acc1','acc2','acc3','gyro1','gyro2','gyro3'])

    #     global dictwriter_count
    #     print("----- count  =  ",dictwriter_count)
    #     print(data[0][0],data[0][1],data[0][2],data[0][3],data[0][4],data[0][5])

        
    #     writer.writerow({'acc1':data[0][0],'acc2':data[0][1],'acc3':data[0][2],
    #                      'gyro1':data[0][3],'gyro2':data[0][4],'gyro3':data[0][5]})

    #     dictwriter_count=dictwriter_count + 1
    #     print("**********")

    #     ''' ***** Data collection end ***** '''

    # """for inference begin"""
    global count, oneData, datalist, light

    if count % 10 != 0 and count !=0:
        print("collecting",count,"/10 data")
        oneData=[data[0][0],data[0][1],data[0][2],data[0][3],data[0][4],data[0][5]]
        datalist.append(oneData)
        count += 1
    else:
        oneData=[data[0][0],data[0][1],data[0][2],data[0][3],data[0][4],data[0][5]]
        datalist.append(oneData)
        print("collected (60 values)")
        count = 1
        oneData = []

        if isinstance(datalist, list):
            # 先轉換成 numpy array 進行動作檢測
            data_array = np.array(datalist).flatten()
            
            # 動作檢測：檢查資料是否有明顯變化
            # 計算加速度和角速度的變化量
            
            # 提取所有加速度值（每3個一組，共10組）
            acc_values = []
            gyro_values = []
            for i in range(0, 60, 6):
                acc_values.extend([data_array[i], data_array[i+1], data_array[i+2]])
                gyro_values.extend([data_array[i+3], data_array[i+4], data_array[i+5]])
            
            # 計算加速度和角速度的標準差（變化量）
            acc_std = np.std(acc_values)
            gyro_std = np.std(gyro_values)
            
            # 設定閾值：如果變化量太小，判斷為無動作
            # 暫時關閉動作檢測，讓所有手勢都能被識別
            ENABLE_MOVEMENT_DETECTION = False  # 設為 False 可關閉動作檢測（用於測試）
            ACC_THRESHOLD = 2.0  # 加速度變化閾值
            GYRO_THRESHOLD = 10.0  # 角速度變化閾值
            
            # 顯示資料統計（除錯用）
            print(f"[DEBUG] Acc std: {acc_std:.2f}, Gyro std: {gyro_std:.2f}")
            print(f"[DEBUG] Thresholds: Acc >= {ACC_THRESHOLD}, Gyro >= {GYRO_THRESHOLD}")
            print(f"[DEBUG] Movement detection: {'ENABLED' if ENABLE_MOVEMENT_DETECTION else 'DISABLED'}")
            
            # 如果關閉動作檢測，直接進行手勢識別
            if not ENABLE_MOVEMENT_DETECTION:
                print("[DEBUG] Movement detection disabled - proceeding with gesture recognition")
                # 直接進行手勢識別，跳過動作檢測
                should_predict = True
            elif acc_std < ACC_THRESHOLD and gyro_std < GYRO_THRESHOLD:
                print("=" * 50)
                print("⚠️  No Movement Detected (無動作)")
                print(f"  Acceleration std: {acc_std:.2f} (threshold: {ACC_THRESHOLD})")
                print(f"  Gyroscope std: {gyro_std:.2f} (threshold: {GYRO_THRESHOLD})")
                print("  💡 Action: No change (保持原狀態)")
                print("=" * 50)
                # 不改變 light 的值，保持原狀態
                datalist = []  # 清空資料，避免記憶體累積
                should_predict = False
            else:
                should_predict = True
            
            # 進行手勢識別
            if should_predict:
                # 有明顯動作，轉換成 DataFrame 並進行手勢識別
                datalist_df = pd.DataFrame(np.array(datalist).reshape(1, -1) , columns=[f"{sensor}{i}-{j}" for i in range(1, 11) for sensor in ['acc', 'gyro'] for j in range(1, 4)])
                
                # 顯示資料範圍（除錯用）
                print(f"[DEBUG] Data shape: {datalist_df.shape}")
                print(f"[DEBUG] Data range: min={datalist_df.values.min():.2f}, max={datalist_df.values.max():.2f}")
                
                # 計算資料統計（與訓練資料比較）
                data_mean = datalist_df.values.mean()
                data_std = datalist_df.values.std()
                print(f"[DEBUG] Data statistics: mean={data_mean:.2f}, std={data_std:.2f}")
                
                predictResult = prediction(datalist_df)
                
                # 顯示原始預測結果（除錯用）
                print(f"[DEBUG] Raw prediction result: {predictResult}")
                print(f"[DEBUG] Prediction type: {type(predictResult)}")
                
                # 如果預測為 CIRCLE 但可能是 CROSS，顯示警告
                if isinstance(predictResult, (list, np.ndarray)):
                    result_value = predictResult[0]
                else:
                    result_value = predictResult
                
                if result_value == 1:
                    # 檢查預測機率，如果信心度不高，可能是誤判
                    if hasattr(model, 'predict_proba'):
                        if scaler is not None:
                            data_scaled = scaler.transform(datalist_df)
                        else:
                            data_scaled = datalist_df
                        proba = model.predict_proba(data_scaled)[0]
                        if proba[1] < 0.7:  # CIRCLE 機率低於 70%
                            print(f"[WARNING] Low confidence prediction! CIRCLE probability: {proba[1]:.2%}")
                            print(f"[WARNING] This might be a misclassified CROSS gesture")

                print("=" * 50)
                print("Gesture Detection Result:")
                print(f"  Prediction: {predictResult[0] if isinstance(predictResult, (list, np.ndarray)) else predictResult}")
                print(f"  Movement detected - Acc std: {acc_std:.2f}, Gyro std: {gyro_std:.2f}")
                
                if isinstance(predictResult, (list, np.ndarray)):
                    result_value = predictResult[0]
                else:
                    result_value = predictResult
                    
                if result_value == 1:
                    print("  ✅ Detected: CIRCLE (畫圓圈)")
                    print("  💡 Action: ON - Light = 100 (最亮)")
                    light = 100
                elif result_value == 0:
                    print("  ❌ Detected: CROSS (畫叉)")
                    print("  💡 Action: OFF - Light = 0 (關閉)")
                    light = 0
                else:
                    print(f"  ⚠️  Unknown gesture: {result_value}")
                    light = 50
                print("=" * 50)
        # else:
        #     print("Invalid gesture")
        #     light = 50

        datalist = []
    # """for inference end"""