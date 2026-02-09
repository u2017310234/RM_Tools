package com.legsync.ui.screens

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.legsync.audio.AudioEngineManager
import com.legsync.audio.NoiseGenerator
import com.legsync.detection.DetectionOutput
import com.legsync.detection.DetectionState
import com.legsync.session.SessionMode
import com.legsync.ui.AppSessionState
import com.legsync.ui.TrackingGreen
import com.legsync.ui.UnstableYellow
import com.legsync.ui.PausedRed

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SessionScreen(
    appState: AppSessionState,
    detectionState: DetectionState,
    currentFreqHz: Double?,
    stability: Double,
    confidence: Double,
    sessionDurationSec: Double,
    mode: SessionMode,
    noiseType: NoiseGenerator.NoiseType,
    modType: AudioEngineManager.ModulationType,
    volume: Float,
    modDepth: Float,
    showBpm: Boolean,
    showDebugOverlay: Boolean,
    debugInfo: DetectionOutput.DebugInfo?,
    onStart: () -> Unit,
    onStop: () -> Unit,
    onSetMode: (SessionMode) -> Unit,
    onSetModType: (AudioEngineManager.ModulationType) -> Unit,
    onSetVolume: (Float) -> Unit,
    onSetModDepth: (Float) -> Unit,
    onNavigateToHistory: () -> Unit,
    onNavigateToSettings: () -> Unit
) {
    val isRunning = appState == AppSessionState.RUNNING
    
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("LegSync") },
                actions = {
                    IconButton(onClick = onNavigateToHistory) {
                        Icon(Icons.Default.History, contentDescription = "历史记录")
                    }
                    IconButton(onClick = onNavigateToSettings) {
                        Icon(Icons.Default.Settings, contentDescription = "设置")
                    }
                }
            )
        }
    ) { paddingValues ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            // Frequency Display
            FrequencyDisplay(
                freqHz = currentFreqHz,
                showBpm = showBpm,
                isRunning = isRunning
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Status indicator
            StatusIndicator(
                state = detectionState,
                confidence = confidence,
                isRunning = isRunning
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Stability bar
            StabilityBar(
                stability = stability,
                isRunning = isRunning
            )
            
            Spacer(modifier = Modifier.height(24.dp))
            
            // Mode selector
            ModeSelector(
                selectedMode = mode,
                onModeSelected = onSetMode,
                enabled = !isRunning
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Modulation type selector
            ModTypeSelector(
                selectedType = modType,
                onTypeSelected = onSetModType,
                enabled = true
            )
            
            Spacer(modifier = Modifier.height(16.dp))
            
            // Volume slider
            SliderControl(
                label = "音量",
                value = volume,
                onValueChange = onSetVolume
            )
            
            // Mod depth slider
            SliderControl(
                label = "调制深度",
                value = modDepth,
                onValueChange = onSetModDepth
            )
            
            Spacer(modifier = Modifier.weight(1f))
            
            // Debug overlay
            if (showDebugOverlay && debugInfo != null) {
                DebugOverlay(debugInfo = debugInfo)
                Spacer(modifier = Modifier.height(16.dp))
            }
            
            // Duration display
            if (isRunning) {
                Text(
                    text = formatDuration(sessionDurationSec),
                    fontSize = 24.sp,
                    fontWeight = FontWeight.Medium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                Spacer(modifier = Modifier.height(16.dp))
            }
            
            // Start/Stop button
            Button(
                onClick = { if (isRunning) onStop() else onStart() },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(64.dp),
                colors = ButtonDefaults.buttonColors(
                    containerColor = if (isRunning) PausedRed else MaterialTheme.colorScheme.primary
                )
            ) {
                Icon(
                    imageVector = if (isRunning) Icons.Default.Stop else Icons.Default.PlayArrow,
                    contentDescription = null,
                    modifier = Modifier.size(32.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = if (isRunning) "停止" else "开始",
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold
                )
            }
        }
    }
}

@Composable
private fun FrequencyDisplay(
    freqHz: Double?,
    showBpm: Boolean,
    isRunning: Boolean
) {
    val displayValue = when {
        !isRunning -> "--"
        freqHz == null -> "--"
        showBpm -> String.format("%.0f", freqHz * 60)
        else -> String.format("%.1f", freqHz)
    }
    
    val unit = if (showBpm) "BPM" else "Hz"
    
    Column(
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = displayValue,
            fontSize = 72.sp,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.primary
        )
        Text(
            text = unit,
            fontSize = 20.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
    }
}

@Composable
private fun StatusIndicator(
    state: DetectionState,
    confidence: Double,
    isRunning: Boolean
) {
    val (color, text) = when {
        !isRunning -> Color.Gray to "就绪"
        state == DetectionState.TRACKING -> TrackingGreen to "追踪中"
        state == DetectionState.LOW_CONFIDENCE -> UnstableYellow to "信号弱"
        state == DetectionState.PAUSED_DUE_TO_MOTION -> PausedRed to "暂停 (移动过大)"
        else -> Color.Gray to "等待..."
    }
    
    val animatedColor by animateColorAsState(
        targetValue = color,
        label = "status_color"
    )
    
    Row(
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(
            modifier = Modifier
                .size(12.dp)
                .clip(CircleShape)
                .background(animatedColor)
        )
        Spacer(modifier = Modifier.width(8.dp))
        Text(
            text = text,
            fontSize = 16.sp,
            fontWeight = FontWeight.Medium
        )
        Spacer(modifier = Modifier.width(8.dp))
        Text(
            text = "(${(confidence * 100).toInt()}%)",
            fontSize = 14.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
    }
}

@Composable
private fun StabilityBar(
    stability: Double,
    isRunning: Boolean
) {
    Column(
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text("稳定度", fontSize = 14.sp)
            Text("${(stability * 100).toInt()}%", fontSize = 14.sp)
        }
        Spacer(modifier = Modifier.height(4.dp))
        LinearProgressIndicator(
            progress = { if (isRunning) stability.toFloat() else 0f },
            modifier = Modifier
                .fillMaxWidth()
                .height(8.dp)
                .clip(RoundedCornerShape(4.dp)),
        )
    }
}

@Composable
private fun ModeSelector(
    selectedMode: SessionMode,
    onModeSelected: (SessionMode) -> Unit,
    enabled: Boolean
) {
    Column {
        Text(
            text = "模式",
            fontSize = 14.sp,
            fontWeight = FontWeight.Medium,
            modifier = Modifier.padding(bottom = 8.dp)
        )
        
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            SessionMode.entries.forEach { mode ->
                FilterChip(
                    selected = selectedMode == mode,
                    onClick = { onModeSelected(mode) },
                    label = { 
                        Text(
                            when (mode) {
                                SessionMode.MIRROR -> "镜像"
                                SessionMode.STABILIZE -> "稳定"
                                SessionMode.GUIDE -> "引导"
                            }
                        )
                    },
                    enabled = enabled,
                    modifier = Modifier.weight(1f)
                )
            }
        }
    }
}

@Composable
private fun ModTypeSelector(
    selectedType: AudioEngineManager.ModulationType,
    onTypeSelected: (AudioEngineManager.ModulationType) -> Unit,
    enabled: Boolean
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Text(
            text = "调制",
            fontSize = 14.sp,
            modifier = Modifier.align(Alignment.CenterVertically)
        )
        
        Spacer(modifier = Modifier.width(8.dp))
        
        FilterChip(
            selected = selectedType == AudioEngineManager.ModulationType.AM,
            onClick = { onTypeSelected(AudioEngineManager.ModulationType.AM) },
            label = { Text("AM") },
            enabled = enabled
        )
        
        FilterChip(
            selected = selectedType == AudioEngineManager.ModulationType.GATE,
            onClick = { onTypeSelected(AudioEngineManager.ModulationType.GATE) },
            label = { Text("Gate") },
            enabled = enabled
        )
    }
}

@Composable
private fun SliderControl(
    label: String,
    value: Float,
    onValueChange: (Float) -> Unit
) {
    Column(
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(label, fontSize = 14.sp)
            Text("${(value * 100).toInt()}%", fontSize = 14.sp)
        }
        Slider(
            value = value,
            onValueChange = onValueChange,
            modifier = Modifier.fillMaxWidth()
        )
    }
}

@Composable
private fun DebugOverlay(
    debugInfo: DetectionOutput.DebugInfo
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.8f)
        )
    ) {
        Column(
            modifier = Modifier.padding(12.dp)
        ) {
            Text(
                text = "🔧 Debug",
                fontWeight = FontWeight.Bold,
                fontSize = 14.sp
            )
            Spacer(modifier = Modifier.height(8.dp))
            
            DebugRow("Axis", debugInfo.selectedAxis)
            DebugRow("RMS", String.format("%.3f", debugInfo.rms))
            DebugRow("Threshold", String.format("%.3f", debugInfo.threshold))
            DebugRow("Peaks", "${debugInfo.peakCount}")
            DebugRow("Raw Freq", debugInfo.rawFreq?.let { String.format("%.2f Hz", it) } ?: "--")
            DebugRow("Smooth Freq", debugInfo.smoothFreq?.let { String.format("%.2f Hz", it) } ?: "--")
        }
    }
}

@Composable
private fun DebugRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(label, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(value, fontSize = 12.sp, fontWeight = FontWeight.Medium)
    }
}

private fun formatDuration(seconds: Double): String {
    val mins = (seconds / 60).toInt()
    val secs = (seconds % 60).toInt()
    return String.format("%02d:%02d", mins, secs)
}
