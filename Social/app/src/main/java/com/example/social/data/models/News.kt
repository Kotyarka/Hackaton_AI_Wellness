package com.example.socialapp.data.models

data class News(
    val id: String = "",
    val title: String,
    val content: String,
    val imageUrl: String = "",
    val date: String
)