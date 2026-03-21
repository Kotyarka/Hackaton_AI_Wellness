package com.example.socialapp.data.models

data class Comment(
    val id: String = "",
    val author: String,
    val content: String,
    val timestamp: Long = System.currentTimeMillis()
)