package com.example.socialapp.data.models

data class ChatMessage(
    val id: String = "",
    val sender: String,
    val message: String,
    val timestamp: Long = System.currentTimeMillis()
)