package com.legsync.ui.screens

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.legsync.ui.CalibrationUiResult
import com.legsync.ui.TrackingGreen
import com.legsync.ui.UnstableYellow
import com.legsync.ui.PausedRed

@Composable
fun CalibrationScreen(
    progress: Float,
    result: CalibrationUiResult?,
    onRetry: () -> Unit,
    onAccept: () -> Unit,
    onCancel: () -> Unit
) {
    val animatedProgress by animateFloatAsState(
        targetValue = progress,
        label = "calibration_progress"
    )
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.SpaceBetween
    ) {
        // Header
        Column(
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(modifier = Modifier.height(32.dp))
            
            Text(
                text = if (result == null) "校准中..." else "校准完成",
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Text(
                text = if (result == null) "请保持抖腿动作" else "",
                fontSize = 16.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
        
        // Progress or Result
        if (result == null) {
            // Calibrating
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
                modifier = Modifier.padding(32.dp)
            ) {
                // Countdown
                val remainingSec = ((1 - progress) * 10).toInt()
                Text(
                    text = "${remainingSec}s",
                    fontSize = 64.sp,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary
                )
                
                Spacer(modifier = Modifier.height(32.dp))
                
                // Progress bar
                LinearProgressIndicator(
                    progress = { animatedProgress },
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(8.dp),
                )
                
                Spacer(modifier = Modifier.height(24.dp))
                
                // Signal indicators
                Card(
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(
                        modifier = Modifier.padding(16.dp)
                    ) {
                        Text(
                            text = "信号质量",
                            fontWeight = FontWeight.Medium,
                            fontSize = 16.sp
                        )
                        
                        Spacer(modifier = Modifier.height(12.dp))
                        
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text("信号强度")
                            LinearProgressIndicator(
                                progress = { (progress * 0.8f).coerceIn(0f, 1f) },
                                modifier = Modifier
                                    .width(150.dp)
                                    .height(6.dp),
                            )
                        }
                        
                        Spacer(modifier = Modifier.height(8.dp))
                        
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text("周期性")
                            LinearProgressIndicator(
                                progress = { (progress * 0.7f).coerceIn(0f, 1f) },
                                modifier = Modifier
                                    .width(150.dp)
                                    .height(6.dp),
                            )
                        }
                    }
                }
            }
            
            // Cancel button
            OutlinedButton(
                onClick = onCancel,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("取消")
            }
        } else {
            // Result display
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
                modifier = Modifier.padding(32.dp)
            ) {
                // Result icon
                val (icon, color, text) = when {
                    result.success -> Triple(Icons.Default.Check, TrackingGreen, "✅ 校准成功")
                    result.message.contains("弱") -> Triple(Icons.Default.Warning, UnstableYellow, "⚠️ 信号较弱")
                    else -> Triple(Icons.Default.Close, PausedRed, "⚠️ 噪声过大")
                }
                
                Icon(
                    imageVector = icon,
                    contentDescription = null,
                    modifier = Modifier.size(80.dp),
                    tint = color
                )
                
                Spacer(modifier = Modifier.height(24.dp))
                
                Text(
                    text = text,
                    fontSize = 24.sp,
                    fontWeight = FontWeight.Bold
                )
                
                Spacer(modifier = Modifier.height(16.dp))
                
                Text(
                    text = result.message,
                    fontSize = 16.sp,
                    textAlign = TextAlign.Center,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                
                Spacer(modifier = Modifier.height(16.dp))
                
                Text(
                    text = "主轴: ${result.primaryAxis}",
                    fontSize = 14.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            
            // Action buttons
            Column(
                modifier = Modifier.fillMaxWidth()
            ) {
                if (result.success) {
                    Button(
                        onClick = onAccept,
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(56.dp)
                    ) {
                        Text("进入会话", fontSize = 18.sp)
                    }
                } else {
                    Button(
                        onClick = onRetry,
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(56.dp)
                    ) {
                        Text("重新校准", fontSize = 18.sp)
                    }
                    
                    Spacer(modifier = Modifier.height(12.dp))
                    
                    OutlinedButton(
                        onClick = onAccept,
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Text("仍然继续")
                    }
                }
            }
        }
    }
}
