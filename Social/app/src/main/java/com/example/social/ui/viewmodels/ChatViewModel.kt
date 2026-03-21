package com.example.social.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.social.data.models.ChatMessage
import com.example.social.data.models.Event
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class ChatViewModel : ViewModel() {

    private val _messages = MutableStateFlow<List<ChatMessage>>(emptyList())
    val messages: StateFlow<List<ChatMessage>> = _messages.asStateFlow()

    private var currentEvent: Event? = null

    fun setEvent(event: Event) {
        currentEvent = event
        loadMessages()
    }

    private fun loadMessages() {
        // В реальном приложении здесь была бы загрузка из базы данных
        _messages.value = listOf(
            ChatMessage(sender = "Система", message = "Добро пожаловать в чат мероприятия! ${currentEvent?.name ?: ""}"),
            ChatMessage(sender = "Организатор", message = "Встречаемся на поле в 18:00")
        )
    }

    fun sendMessage(message: String, sender: String) {
        viewModelScope.launch {
            val newMessage = ChatMessage(
                id = System.currentTimeMillis().toString(),
                sender = sender,
                message = message,
                timestamp = System.currentTimeMillis()
            )
            _messages.value = _messages.value + newMessage
        }
    }
}