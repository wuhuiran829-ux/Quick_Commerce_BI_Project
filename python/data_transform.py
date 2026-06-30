import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def build_advanced_mock_engine(num_orders=1000000, days=30):
    np.random.seed(42)
    start_date = datetime(2026, 6, 1)
    print(f"🚀 正在合成 {num_orders} 条带有真实大厂业务内鬼的全链路履约数据...")

    # 1. 快速生成高仿真维度数据
    stores = pd.DataFrame({
        'warehouse_id': [1, 2, 3, 4, 5],
        'warehouse_name': ['天河体育西仓', '海珠客村仓', '越秀淘金仓', '白云三元里仓', '荔湾长寿路仓'],
        'city': ['广州市'] * 5,
        'coverage_radius_km': [2.5, 3.0, 2.0, 3.5, 2.2],
        'temperature_zone_type': ['全温层', '全温层', '全温层', '常温仓', '全温层'],
        'courier_base_count': [40, 50, 35, 55, 38]
    })
    
    skus = pd.DataFrame({
        'sku_id': [101, 102, 103, 104, 105],
        'product_name': ['低温波兰鲜牛奶1L', '活捕珍宝蟹700g', '智利高甜车厘子500g', '全麦吐司面包', '常温精制优质大米5kg'],
        'category_l1': ['乳品烘焙', '生鲜', '生鲜', '乳品烘焙', '粮油副食'],
        'category_l2': ['低温鲜奶', '海鲜水产', '新鲜水果', '烘焙糕点', '粮油米面'],
        'temperature_zone': ['冷藏', '冷冻', '冷藏', '常温', '常温'],
        'shelf_life_days': [7, 3, 5, 4, 180],
        'cost_price': [11.20, 118.00, 45.00, 6.80, 32.00]
    })
    
    users = pd.DataFrame({
        'user_id': np.arange(20001, 25001),
        'register_date': [datetime(2025, 1, 1) + timedelta(days=int(i)) for i in np.random.randint(0, 400, 5000)],
        'user_segment': np.random.choice(['High-Frequency', 'Medium-Frequency', 'Low-Frequency'], 5000, p=[0.2, 0.5, 0.3]),
        'is_vip_user': np.random.choice([1, 0], 5000, p=[0.15, 0.85])
    })
    
    couriers = pd.DataFrame({
        'courier_id': np.arange(501, 701),
        'courier_name': [f'骑手_{i}' for i in range(501, 701)],
        'work_type': np.random.choice(['Full-Time', 'Crowdsourced'], 200, p=[0.7, 0.3]),
        'vehicle_type': ['Electric-Bike'] * 200
    })

    # 2. 生成全链路履约事实表基底
    order_ids = np.random.randint(10000000, 99900000, size=num_orders)
    chosen_users = np.random.choice(users['user_id'], size=num_orders)
    chosen_stores = np.random.choice(stores['warehouse_id'], size=num_orders)
    chosen_skus = np.random.choice(skus['sku_id'], size=num_orders)
    chosen_couriers = np.random.choice(couriers['courier_id'], size=num_orders)
    quantities = np.random.choice([1, 2, 3], size=num_orders, p=[0.7, 0.2, 0.1])
    
    # 模拟晴雨天 (12% 概率下雨)
    weathers = np.random.choice(['Sunny', 'Rainy'], size=num_orders, p=[0.88, 0.12])
    
    # 时间序列均匀分布
    random_deltas = np.random.randint(0, days * 24 * 60, size=num_orders)
    create_times = np.array([start_date + timedelta(minutes=int(d)) for d in random_deltas])
    
    print("🕵️‍♂️ 正在实施精准的‘业务故障’切片注入...")
    
    # ------------------ 核心改装：业务异常注入 ------------------
    # 【噪点 A】：设定常态下基础仓内时效为 7 分钟
    wh_duration = np.random.normal(7, 1.5, size=num_orders)
    
    # 注入内鬼 1：3号前置仓物理动线严重混乱，拣货时间整体暴增 1.5 倍
    wh_duration[chosen_stores == 3] *= 1.50
    # 注入内鬼 2：102号商品是活鲜（珍宝蟹），需要现场捞取、控水、充氧打包，打包强制延时 5 分钟
    wh_duration[chosen_skus == 102] += 5.0
    wh_duration = np.clip(wh_duration, 3, 30)
    
    # 【噪点 B】：设定常态下基础配送时效为 12 分钟
    delivery_duration = np.random.normal(12, 2.5, size=num_orders)
    
    # 注入内鬼 3：雨天极端天气，两轮电动车大面积打滑，路况恶化，配送时间惨烈飙升 2.3 倍
    delivery_duration[weathers == 'Rainy'] *= 2.3
    delivery_duration = np.clip(delivery_duration, 5, 50)
    # ---------------------------------------------------------
    
    # 向量化计算全链路各个关键节点的时间戳
    pick_times = create_times + pd.to_timedelta(wh_duration, unit='m')
    out_wh_times = pick_times + pd.to_timedelta(np.random.uniform(1.0, 3.0, size=num_orders), unit='m') # 骑手接单等待
    deliv_times = out_wh_times + pd.to_timedelta(delivery_duration, unit='m')
    promise_times = create_times + pd.to_timedelta(30, unit='m') # 30分钟极速达承诺线
    
    # 计算财务流水
    prices = skus.set_index('sku_id')['cost_price'].to_dict()
    cost_series = np.array([prices[s] for s in chosen_skus])
    gross_rev = cost_series * 1.35 * quantities
    actual_pd = gross_rev * np.random.choice([1.0, 0.9, 0.85], size=num_orders, p=[0.8, 0.15, 0.05])
    
    fulfillment_fact = pd.DataFrame({
        'order_id': order_ids, 'user_id': chosen_users, 'warehouse_id': chosen_stores,
        'sku_id': chosen_skus, 'courier_id': chosen_couriers, 'sales_quantity': quantities,
        'gross_revenue': np.round(gross_rev, 2), 'actual_paid': np.round(actual_pd, 2),
        'weather_condition': weathers, 'create_time': create_times,
        'pick_complete_time': pick_times, 'out_warehouse_time': out_wh_times,
        'delivery_time': deliv_times, 'promise_delivery_time': promise_times
    })

    # 3. 生成每日库存快照事实表 (Fact B - 用于控损指标分析)
    print("❄️ 正在同步构建日终库存快照与货损报损数据流...")
    inv_records = []
    date_list = [start_date.date() + timedelta(days=i) for i in range(days)]
    
    for dt in date_list:
        for wh in [1, 2, 3, 4, 5]:
            for s_id in [101, 102, 103, 104, 105]:
                is_fresh = s_id in [101, 102, 103, 104]
                base_stock = np.random.randint(40, 120) if is_fresh else np.random.randint(300, 800)
                locked = np.random.randint(5, 20)
                
                # 注入内鬼 4：3号仓由于严重超时导致大批生鲜商品滞销过期，货损率额外翻 3 倍
                waste_p = 0.08 if (wh == 3 and is_fresh) else (0.02 if is_fresh else 0.001)
                waste = int(base_stock * np.random.uniform(0, waste_p))
                receive = np.random.choice([0, 50, 100], p=[0.4, 0.4, 0.2]) if is_fresh else np.random.choice([0, 200], p=[0.7, 0.3])
                
                inv_records.append([dt, wh, s_id, base_stock, locked, waste, receive])
                
    inventory_fact = pd.DataFrame(inv_records, columns=[
        'snapshot_date', 'warehouse_id', 'sku_id', 'stock_on_hand', 'stock_locked', 'waste_quantity', 'receive_quantity'
    ])

    # 4. 批量落盘
    print("💾 数据集批量落盘中...")
    stores.to_csv('dim_dark_store.csv', index=False)
    skus.to_csv('dim_sku.csv', index=False)
    users.to_csv('dim_user.csv', index=False)
    couriers.to_csv('dim_courier.csv', index=False)
    fulfillment_fact.to_csv('fact_order_fulfillment.csv', index=False)
    inventory_fact.to_csv('fact_inventory_daily.csv', index=False)
    print("✨ [SUCCESS] 6大维度与事实表CSV文件已全线升级完毕！")

if __name__ == "__main__":
    build_advanced_mock_engine(num_orders=1000000)