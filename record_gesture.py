"""
錄製手勢資料的工具
使用方法：
1. 執行 python record_gesture.py
2. 選擇要錄製的手勢類型（CROSS 或 CIRCLE）
3. 開始做手勢，程式會自動收集資料
4. 按 Ctrl+C 停止錄製
5. 資料會自動儲存到對應的 CSV 檔案
"""
import csv
import time
import sys
import signal
from datetime import datetime

# 導入 IoTtalk 相關模組
import DAN
import SA

# 全域變數
recording = True
data_count = 0
recorded_data = []

def signal_handler(sig, frame):
    """處理 Ctrl+C 訊號"""
    global recording
    print("\n\n停止錄製...")
    recording = False

def save_data(filename, data):
    """儲存資料到 CSV 檔案"""
    with open(filename, 'a', newline='') as file:
        writer = csv.writer(file)
        for row in data:
            writer.writerow(row)
    print(f"\n已儲存 {len(data)} 筆資料到 {filename}")

def record_gesture_data(gesture_type):
    """錄製手勢資料"""
    global recording, data_count, recorded_data
    
    print("\n" + "=" * 60)
    print(f"開始錄製 {gesture_type} 手勢資料")
    print("=" * 60)
    print("\n說明：")
    print("1. 開始做手勢（持續動作）")
    print("2. 程式會自動收集感測資料")
    print("3. 按 Ctrl+C 停止錄製")
    print("\n準備好了嗎？3 秒後開始錄製...")
    time.sleep(3)
    
    print("\n開始錄製！請開始做手勢...")
    print("（按 Ctrl+C 停止）\n")
    
    # 註冊訊號處理器
    signal.signal(signal.SIGINT, signal_handler)
    
    # 連接到 IoTtalk
    ServerURL = SA.ServerURL
    device_id = SA.device_id
    if device_id == None:
        device_id = DAN.get_mac_addr()
    
    result = DAN.device_registration_with_retry(ServerURL, device_id)
    print(f"已連接到 IoTtalk: {result['server']}")
    
    # 開始收集資料
    last_data = None
    while recording:
        try:
            # 從 IoTtalk 拉取資料
            ODF_data = DAN.pull('Dummy_Control')
            
            if ODF_data and ODF_data != last_data:
                # 解析資料（假設格式是 [accX, accY, accZ, gyroX, gyroY, gyroZ]）
                if isinstance(ODF_data, list) and len(ODF_data) >= 6:
                    # 直接使用資料
                    data_row = ODF_data[:6]
                elif isinstance(ODF_data, list) and len(ODF_data) > 0:
                    if isinstance(ODF_data[0], list) and len(ODF_data[0]) >= 6:
                        data_row = ODF_data[0][:6]
                    else:
                        print(f"[WARNING] 資料格式不符預期: {ODF_data}")
                        time.sleep(0.1)
                        continue
                else:
                    print(f"[WARNING] 無法解析資料: {ODF_data}")
                    time.sleep(0.1)
                    continue
                
                # 儲存資料
                recorded_data.append(data_row)
                data_count += 1
                last_data = ODF_data
                
                # 顯示進度
                if data_count % 10 == 0:
                    print(f"已收集 {data_count} 筆資料...", end='\r')
                
                time.sleep(0.1)  # 控制收集頻率
            else:
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            recording = False
            break
        except Exception as e:
            print(f"\n[ERROR] 發生錯誤: {e}")
            time.sleep(0.5)
    
    # 儲存資料
    if recorded_data:
        filename = f"{gesture_type.lower()}_recorded.csv"
        save_data(filename, recorded_data)
        print(f"\n總共錄製了 {data_count} 筆資料")
        print(f"檔案已儲存為: {filename}")
        print("\n下一步：")
        print(f"1. 檢查 {filename} 檔案")
        print(f"2. 如果資料正確，可以：")
        print(f"   - 直接替換 {gesture_type.lower()}.csv")
        print(f"   - 或合併到現有的 {gesture_type.lower()}.csv")
        print(f"3. 重新執行 combine_csv.py 和 train.py")
    else:
        print("\n沒有錄製到任何資料")
    
    # 斷開連接
    DAN.deregister()

def main():
    """主程式"""
    print("=" * 60)
    print("手勢資料錄製工具")
    print("=" * 60)
    print("\n請選擇要錄製的手勢類型：")
    print("1. CROSS (畫叉)")
    print("2. CIRCLE (畫圓圈)")
    
    choice = input("\n請輸入選項 (1 或 2): ").strip()
    
    if choice == '1':
        gesture_type = 'CROSS'
    elif choice == '2':
        gesture_type = 'CIRCLE'
    else:
        print("無效的選項，預設為 CROSS")
        gesture_type = 'CROSS'
    
    try:
        record_gesture_data(gesture_type)
    except Exception as e:
        print(f"\n[ERROR] 發生錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()

