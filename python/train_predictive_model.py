import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# 解决画图时中文乱码问题
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def run_delivery_ml_pipeline():
    print("📥 正在从本地数仓根目录提取高仿真事实表与维度表...")
    df_order = pd.read_csv('fact_order_fulfillment.csv')
    df_sku = pd.read_csv('dim_sku.csv')
    
    # 2. 跨表打通：将商品维度表里的一级品类（category_l1）揉进事实表，扩充特征空间
    df = pd.merge(df_order, df_sku[['sku_id', 'category_l1']], on='sku_id', how='left')
    
    print("⚙️ 正在执行工业级特征工程（Feature Engineering）...")
    # 【核心构建：打上分类标签（Target Object）】
    # 如果实际送达时间大于承诺时间，定义为超时（1），否则为正常履约（0）
    df['is_delayed'] = (df['delivery_time'] > df['promise_delivery_time']).astype(int)
    
    # 【时间序列解构特征】
    # 下单时间包含巨大的波峰波谷效应，必须拆解成独立特征
    df['create_time'] = pd.to_datetime(df['create_time'])
    df['order_hour'] = df['create_time'].dt.hour          # 下单处于一天中的哪小时（0-23）
    df['order_dayofweek'] = df['create_time'].dt.dayofweek # 下单处于星期几（0-6）
    
    # 3. 特征选择
    feature_cols = [
        'warehouse_id',      # 哪个前置仓发出
        'category_l1',       # 商品大类（生鲜打包慢，粮油米面沉）
        'sales_quantity',    # 购买件数
        'weather_condition', # 当天天气（晴/雨）
        'order_hour',        # 下单小时
        'order_dayofweek'    # 星期几
    ]
    
    X = df[feature_cols].copy()
    y = df['is_delayed']
    
    # 4. 独热编码（One-Hot Encoding）：将仓储ID、天气、品类等分类变量转化为哑变量，供算法引擎识别
    X = pd.get_dummies(X, columns=['warehouse_id', 'category_l1', 'weather_condition'], drop_first=True)
    
    print(f"📊 特征工程构建完毕。当前特征矩阵维度: {X.shape}")
    
    # 5. 严格划分数据集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("🤖 正在启动随机森林（Random Forest）集成学习分类器")
    model = RandomForestClassifier(n_estimators=50, max_depth=12, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    
    print("🏁 训练完成！正在对 20 万条测试集卷子进行严苛阅卷")
    # 预测概率与类别
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    # 6. 算法评估报告
    print("\n======= 📜 工业级模型精确度量评估报告 =======")
    print(classification_report(y_test, y_pred, target_names=['正常履约', '延迟爆单']))
    
    auc = roc_auc_score(y_test, y_prob)
    print(f"📈 区分度指标 AUC-ROC Score: {auc:.4f} (越接近1代表模型分流能力越强)")
    print("================================================\n")
    
    # 7. 提取高光：特征重要性（Feature Importance）
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]
    
    print("🔥 算法引擎输出：核心业务驱动特征贡献度排行:")
    for f in range(X.shape[1]):
        print(f"{f + 1}. 特征: {X.columns[indices[f]]:<30} 贡献权重: {importances[indices[f]]*100:.2f}%")
        
    # 8. 绘制特征重要性柱状图并保存
    plt.figure(figsize=(10, 6))
    sns.barplot(x=importances[indices][:8], y=X.columns[indices][:8], palette="viridis")
    plt.title("即时零售履约超时预测 - Top 8 核心特征贡献度", fontsize=14)
    plt.xlabel("特征相对重要性权重")
    plt.tight_layout()
    plt.savefig('python/feature_importance.png')
    print("\n💾 ✨ [SUCCESS] 特征重要性诊断图已成功导出至 python/feature_importance.png！")

if __name__ == "__main__":
    run_delivery_ml_pipeline()