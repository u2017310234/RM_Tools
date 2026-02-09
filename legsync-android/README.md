# LegSync Android MVP

抖腿频率驱动白噪声调制的 Android 应用。使用手机加速度计实时估计抖腿频率，驱动白噪声的幅度调制。

## 功能特性

### 核心功能
- **抖腿检测**: 使用手机加速度计（优先线性加速度）检测抖腿频率
- **白噪声调制**: 支持 AM（幅度调制）和 Gate（门控）两种调制方式
- **三种模式**:
  - Mirror: 直接镜像抖腿频率
  - Stabilize: EMA 平滑后的频率
  - Guide: 带偏移的引导频率（默认 -5%）
- **自动降级**: 检测到走动或信号弱时自动淡出音频
- **历史记录**: 本地保存每次会话的统计数据

### 技术栈
- **语言**: Kotlin
- **UI**: Jetpack Compose
- **架构**: MVVM (ViewModel + StateFlow)
- **传感器**: SensorManager
- **音频**: AudioTrack (MODE_STREAM)
- **存储**: Room Database
- **最低 SDK**: 26 (Android 8.0)

## 项目结构

```
app/src/main/java/com/legsync/
├── Defaults.kt              # 默认配置参数
├── MainActivity.kt          # 主 Activity 和 Compose 导航
├── LegSyncApplication.kt    # Application 类
├── ViewModelFactory.kt      # ViewModel 工厂
│
├── sensor/
│   ├── MotionSample.kt      # 运动数据模型
│   └── SensorService.kt     # 传感器管理
│
├── detection/
│   ├── DetectionState.kt    # 检测状态枚举
│   ├── DetectionOutput.kt   # 检测输出数据
│   └── FrequencyEstimator.kt # 频率估计算法（纯 Kotlin）
│
├── audio/
│   ├── NoiseGenerator.kt    # 噪声生成器
│   └── AudioEngineManager.kt # 音频引擎管理
│
├── session/
│   ├── SessionManager.kt    # 会话管理
│   └── StatsAggregator.kt   # 统计聚合（可单测）
│
├── data/
│   ├── AppDatabase.kt       # Room 数据库
│   ├── SessionRecordEntity.kt # 会话记录实体
│   ├── SessionDao.kt        # DAO 接口
│   └── SessionRepository.kt # 仓库层
│
└── ui/
    ├── Theme.kt             # Material 3 主题
    ├── Navigation.kt        # 导航定义
    ├── UiState.kt           # UI 状态
    ├── UiEvent.kt           # UI 事件
    ├── MainViewModel.kt     # 主 ViewModel
    └── screens/
        ├── OnboardingScreen.kt
        ├── CalibrationScreen.kt
        ├── SessionScreen.kt
        ├── SummaryScreen.kt
        ├── HistoryScreen.kt
        └── SettingsScreen.kt
```

## 快速开始

### 1. 环境要求
- Android Studio Hedgehog (2023.1.1) 或更高版本
- JDK 17
- Android SDK 34

### 2. 构建项目
```bash
cd legsync-android
./gradlew assembleDebug
```

### 3. 运行测试
```bash
./gradlew test
```

### 4. 安装到设备
```bash
./gradlew installDebug
```

## 使用流程

1. **放置手机**: 将手机放入裤兜贴紧大腿，或绑在小腿
2. **校准**: 首次使用进行 10 秒校准，确定主轴和信号特征
3. **开始会话**: 点击开始按钮，抖腿时会听到同步的白噪声调制
4. **调整设置**: 可切换模式、调制类型、音量和调制深度
5. **结束并保存**: 停止后可评分并保存记录

## 算法说明

### 频率估计
1. **轴选择**: 校准期间选择方差最大的轴作为主轴
2. **高通滤波**: 去除重力/低频漂移
3. **峰值检测**: 自适应阈值检测局部极大值
4. **频率计算**: 使用峰间隔的中值估计频率
5. **稳定度**: 基于峰间隔的变异系数
6. **置信度**: 综合峰数量、稳定度和幅度一致性

### 调制方式
- **AM (幅度调制)**: 
  ```
  envelope = (1 - depth) + depth * 0.5 * (1 + sin(phase))
  ```
- **Gate (门控)**: 相位过零触发脉冲，带 attack/decay 包络

## 默认参数

| 参数 | 值 | 说明 |
|------|-----|------|
| sampleRateHz | 50 | 传感器采样率 |
| minFreqHz | 0.8 | 最低检测频率 |
| maxFreqHz | 8.0 | 最高检测频率 |
| peakThresholdK | 1.2 | 峰值检测阈值系数 |
| stabilizeAlpha | 0.2 | EMA 平滑系数 |
| confidenceLow | 0.35 | 低置信度阈值 |
| confidenceHigh | 0.6 | 高置信度阈值 |
| fadeMs | 200 | 淡入淡出时间 |
| modDepthDefault | 0.6 | 默认调制深度 |
| guideOffsetDefault | -0.05 | 引导模式默认偏移 |
| audioSampleRate | 48000 | 音频采样率 |

## 调试功能

在设置中启用 Debug Overlay 可以看到：
- 选中的主轴
- RMS 值
- 峰值检测阈值
- 最近 2 秒的峰数量
- 原始频率和平滑频率
- 置信度和稳定度

## 验收标准

### 功能验收
- [ ] 无网络可运行、无崩溃
- [ ] Start 后 2 秒内持续抖腿 → 频率出现并稳定
- [ ] 停止抖腿后 1 秒内 confidence 降低并触发淡出
- [ ] 走动/大幅移动 → 自动降级并提示
- [ ] Stop → Summary → Save 后 History 可见记录

### 音频体验
- [ ] 频率变化/切模式不应有明显爆音
- [ ] 音量滑动响应平滑不卡顿
- [ ] 传感器回调不阻塞 UI（保持 60fps）

## 许可证

MIT License
