package com.example.socialapp.data.models

data class Post(
    val id: String = "",
    val author: String,
    val authorAvatar: String = "",
    val content: String,
    val timestamp: Long = System.currentTimeMillis(),
    val likes: Int = 0,
    val comments: List<Comment> = emptyList()
)