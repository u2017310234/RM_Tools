package com.legsync.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.filled.StarBorder
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.legsync.ui.SessionSummaryUi

@Composable
fun SummaryScreen(
    summary: SessionSummaryUi?,
    ratingFocus: Int,
    ratingComfort: Int,
    showBpm: Boolean,
    onFocusRatingChange: (Int) -> Unit,
    onComfortRatingChange: (Int) -> Unit,
    onSave: () -> Unit,
    onDiscard: () -> Unit
) {
    if (summary == null) return
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = "会话完成",
            fontSize = 28.sp,
            fontWeight = FontWeight.Bold
        )
        
        Spacer(modifier = Modifier.height(32.dp))
        
        // Stats card
        Card(
            modifier = Modifier.fillMaxWidth()
        ) {
            Column(
                modifier = Modifier.padding(20.dp)
            ) {
                // Duration
                StatRow(
                    label = "时长",
                    value = formatDuration(summary.durationSec)
                )
                
                HorizontalDivider(modifier = Modifier.padding(vertical = 12.dp))
                
                // Frequency stats
                val avgDisplay = if (showBpm) {
                    summary.avgFreqHz?.let { String.format("%.0f BPM", it * 60) } ?: "--"
                } else {
                    summary.avgFreqHz?.let { String.format("%.1f Hz", it) } ?: "--"
                }
                
                StatRow(
                    label = "平均频率",
                    value = avgDisplay
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                // Frequency range
                val minDisplay = if (showBpm) {
                    summary.minFreqHz?.let { String.format("%.0f", it * 60) } ?: "--"
                } else {
                    summary.minFreqHz?.let { String.format("%.1f", it) } ?: "--"
                }
                val maxDisplay = if (showBpm) {
                    summary.maxFreqHz?.let { String.format("%.0f", it * 60) } ?: "--"
                } else {
                    summary.maxFreqHz?.let { String.format("%.1f", it) } ?: "--"
                }
                
                StatRow(
                    label = "频率范围",
                    value = "$minDisplay - $maxDisplay"
                )
                
                HorizontalDivider(modifier = Modifier.padding(vertical = 12.dp))
                
                // Stability
                StatRow(
                    label = "平均稳定度",
                    value = "${(summary.avgStability * 100).toInt()}%"
                )
                
                Spacer(modifier = Modifier.height(8.dp))
                
                // Confidence
                StatRow(
                    label = "平均置信度",
                    value = "${(summary.avgConfidence * 100).toInt()}%"
                )
                
                HorizontalDivider(modifier = Modifier.padding(vertical = 12.dp))
                
                // Mode
                StatRow(
                    label = "模式",
                    value = when (summary.mode) {
                        "MIRROR" -> "镜像"
                        "STABILIZE" -> "稳定"
                        "GUIDE" -> "引导"
                        else -> summary.mode
                    }
                )
            }
        }
        
        Spacer(modifier = Modifier.height(24.dp))
        
        // Ratings
        Text(
            text = "主观评价",
            fontSize = 18.sp,
            fontWeight = FontWeight.Medium
        )
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Focus rating
        RatingRow(
            label = "专注程度",
            rating = ratingFocus,
            onRatingChange = onFocusRatingChange
        )
        
        Spacer(modifier = Modifier.height(12.dp))
        
        // Comfort rating
        RatingRow(
            label = "舒适程度",
            rating = ratingComfort,
            onRatingChange = onComfortRatingChange
        )
        
        Spacer(modifier = Modifier.weight(1f))
        
        // Action buttons
        Button(
            onClick = onSave,
            modifier = Modifier
                .fillMaxWidth()
                .height(56.dp)
        ) {
            Text("保存记录", fontSize = 18.sp)
        }
        
        Spacer(modifier = Modifier.height(12.dp))
        
        TextButton(
            onClick = onDiscard,
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("不保存")
        }
    }
}

@Composable
private fun StatRow(
    label: String,
    value: String
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(
            text = label,
            fontSize = 16.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Text(
            text = value,
            fontSize = 16.sp,
            fontWeight = FontWeight.Medium
        )
    }
}

@Composable
private fun RatingRow(
    label: String,
    rating: Int,
    onRatingChange: (Int) -> Unit
) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier.fillMaxWidth()
    ) {
        Text(
            text = label,
            fontSize = 14.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        
        Spacer(modifier = Modifier.height(8.dp))
        
        Row(
            horizontalArrangement = Arrangement.Center
        ) {
            (1..5).forEach { index ->
                IconButton(
                    onClick = { onRatingChange(index) }
                ) {
                    Icon(
                        imageVector = if (index <= rating) Icons.Default.Star else Icons.Default.StarBorder,
                        contentDescription = null,
                        tint = if (index <= rating) {
                            MaterialTheme.colorScheme.primary
                        } else {
                            MaterialTheme.colorScheme.onSurfaceVariant
                        },
                        modifier = Modifier.size(32.dp)
                    )
                }
            }
        }
    }
}

private fun formatDuration(seconds: Double): String {
    val mins = (seconds / 60).toInt()
    val secs = (seconds % 60).toInt()
    return if (mins > 0) {
        "${mins}分${secs}秒"
    } else {
        "${secs}秒"
    }
}
