import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import StandardScaler


# Load dataset
data = pd.read_csv("combinedData.csv")

# Split features and labels
X = data.drop('label', axis='columns')
y = data['label']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=10)

# 資料標準化（改善 CROSS 識別準確度）
# 因為 CROSS 的數值範圍比 CIRCLE 大，標準化可以讓模型更公平地學習兩種手勢
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 計算類別權重（平衡樣本，改善 CROSS 識別）
# 如果 CROSS 樣本較少或較難識別，給予較高權重
class_counts = y_train.value_counts()
class_weight = {0: len(y_train) / (2 * class_counts[0]),  # CROSS 權重
                1: len(y_train) / (2 * class_counts[1])}  # CIRCLE 權重
print(f"Class weights: {class_weight}")

'''Logistic Regression Classifier with improved parameters'''
# 參數說明：
# - max_iter=2000: 增加迭代次數，確保收斂
# - class_weight='balanced': 自動平衡類別權重，改善少數類別（CROSS）的識別
# - C=1.0: 正則化強度（較小值 = 較強正則化，防止過擬合）
# - solver='lbfgs': 適合小數據集的優化算法
model = LogisticRegression(
    max_iter=2000,
    class_weight='balanced',  # 自動平衡類別權重
    C=1.0,  # 正則化參數
    solver='lbfgs',
    random_state=42
) 
model.fit(X_train_scaled, y_train)

# Model score (accuracy)
log_reg_acc = model.score(X_test_scaled, y_test)
print("Logistic Regression Model Score =", log_reg_acc)

# 分別計算各類別的準確度
y_pred = model.predict(X_test_scaled)
cm = confusion_matrix(y_test, y_pred)

# 計算各類別的準確度
print("\n各類別識別準確度：")
print(f"  CROSS (0) 正確率: {cm[0][0] / (cm[0][0] + cm[0][1]) * 100:.2f}% ({cm[0][0]}/{cm[0][0] + cm[0][1]})")
print(f"  CIRCLE (1) 正確率: {cm[1][1] / (cm[1][0] + cm[1][1]) * 100:.2f}% ({cm[1][1]}/{cm[1][0] + cm[1][1]})")

# 儲存 scaler（推論時也需要使用）
scaler_file = "scaler.pkl"
with open(scaler_file, 'wb') as file:
    pickle.dump(scaler, file)
print(f"\nScaler saved to {scaler_file}")

'''Confusion Matrix and Accuracy Plot'''

fig, axes = plt.subplots(1, 2, figsize=(10, 4))

# Accuracy bar plot
axes[0].bar(["Logistic Regression"], [log_reg_acc], color='green')
axes[0].set_ylim(0, 1)
axes[0].set_ylabel("Accuracy")
axes[0].set_title("Logistic Regression Model Accuracy")
axes[0].grid(axis='y', linestyle='--', alpha=0.7)

# Confusion matrix heatmap
sns.heatmap(cm, annot=True, fmt="d", cmap="Greens", ax=axes[1])
axes[1].set_xlabel("Predicted Label")
axes[1].set_ylabel("True Label")
axes[1].set_title("Confusion Matrix")

# Show plots
plt.tight_layout()
plt.show()

# Save model
model_file = "Logistic_regression_model.pkl"
with open(model_file, 'wb') as file:
    pickle.dump(model, file)

print("Model Saved Successfully!")
