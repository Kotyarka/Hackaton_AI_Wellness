package com.example.socialapp.data.models

data class Event(
    val id: String = "",
    val name: String,
    val sportType: String,
    val creator: String,
    val currentParticipants: Int = 1,
    val maxParticipants: Int,
    val latitude: Double,
    val longitude: Double,
    val locationName: String
) {
    val isFull: Boolean get() = currentParticipants >= maxParticipants
}