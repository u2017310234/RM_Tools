package com.legsync.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.legsync.ui.SettingsState

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SettingsScreen(
    settings: SettingsState,
    onNavigateBack: () -> Unit,
    onToggleBpm: (Boolean) -> Unit,
    onSetSampleRate: (Int) -> Unit,
    onSetGuideOffset: (Int) -> Unit,
    onSetMaxVolume: (Float) -> Unit,
    onToggleAutoDowngrade: (Boolean) -> Unit,
    onToggleDebugOverlay: (Boolean) -> Unit
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("设置") },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "返回")
                    }
                }
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .verticalScroll(rememberScrollState())
                .padding(16.dp)
        ) {
            // Display settings
            SettingsSection(title = "显示") {
                SwitchSetting(
                    title = "使用 BPM 显示",
                    subtitle = "将频率转换为每分钟次数显示",
                    checked = settings.showBpm,
                    onCheckedChange = onToggleBpm
                )
            }
            
            Spacer(modifier = Modifier.height(24.dp))
            
            // Sensor settings
            SettingsSection(title = "传感器") {
                Text(
                    text = "采样率",
                    fontSize = 16.sp
                )
                Spacer(modifier = Modifier.height(8.dp))
                Row(
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    FilterChip(
                        selected = settings.sampleRateHz == 50,
                        onClick = { onSetSampleRate(50) },
                        label = { Text("50 Hz") }
                    )
                    FilterChip(
                        selected = settings.sampleRateHz == 100,
                        onClick = { onSetSampleRate(100) },
                        label = { Text("100 Hz") }
                    )
                }
                
                Spacer(modifier = Modifier.height(4.dp))
                Text(
                    text = "更高采样率更精确，但可能更耗电",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            
            Spacer(modifier = Modifier.height(24.dp))
            
            // Guide mode settings
            SettingsSection(title = "引导模式") {
                Text(
                    text = "频率偏移: ${if (settings.guideOffsetPercent >= 0) "+" else ""}${settings.guideOffsetPercent}%",
                    fontSize = 16.sp
                )
                Spacer(modifier = Modifier.height(8.dp))
                Slider(
                    value = settings.guideOffsetPercent.toFloat(),
                    onValueChange = { onSetGuideOffset(it.toInt()) },
                    valueRange = -10f..10f,
                    steps = 19,
                    modifier = Modifier.fillMaxWidth()
                )
                Text(
                    text = "负值会引导降低频率，正值会引导提高频率",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            
            Spacer(modifier = Modifier.height(24.dp))
            
            // Audio settings
            SettingsSection(title = "音频") {
                Text(
                    text = "最大音量: ${(settings.maxVolume * 100).toInt()}%",
                    fontSize = 16.sp
                )
                Spacer(modifier = Modifier.height(8.dp))
                Slider(
                    value = settings.maxVolume,
                    onValueChange = onSetMaxVolume,
                    modifier = Modifier.fillMaxWidth()
                )
                Text(
                    text = "限制最大音量保护听力",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            
            Spacer(modifier = Modifier.height(24.dp))
            
            // Behavior settings
            SettingsSection(title = "行为") {
                SwitchSetting(
                    title = "自动降级",
                    subtitle = "检测到大幅移动或信号弱时自动暂停音频调制",
                    checked = settings.autoDowngradeEnabled,
                    onCheckedChange = onToggleAutoDowngrade
                )
            }
            
            Spacer(modifier = Modifier.height(24.dp))
            
            // Debug settings
            SettingsSection(title = "开发者") {
                SwitchSetting(
                    title = "调试覆盖层",
                    subtitle = "显示传感器和检测算法的详细信息",
                    checked = settings.debugOverlayEnabled,
                    onCheckedChange = onToggleDebugOverlay
                )
            }
            
            Spacer(modifier = Modifier.height(32.dp))
            
            // App info
            Text(
                text = "LegSync MVP v1.0.0",
                fontSize = 14.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.align(Alignment.CenterHorizontally)
            )
        }
    }
}

@Composable
private fun SettingsSection(
    title: String,
    content: @Composable ColumnScope.() -> Unit
) {
    Column {
        Text(
            text = title,
            fontSize = 14.sp,
            fontWeight = FontWeight.Medium,
            color = MaterialTheme.colorScheme.primary
        )
        Spacer(modifier = Modifier.height(12.dp))
        Card(
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(
                modifier = Modifier.padding(16.dp),
                content = content
            )
        }
    }
}

@Composable
private fun SwitchSetting(
    title: String,
    subtitle: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(
            modifier = Modifier.weight(1f)
        ) {
            Text(
                text = title,
                fontSize = 16.sp
            )
            Text(
                text = subtitle,
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
        
        Spacer(modifier = Modifier.width(16.dp))
        
        Switch(
            checked = checked,
            onCheckedChange = onCheckedChange
        )
    }
}
