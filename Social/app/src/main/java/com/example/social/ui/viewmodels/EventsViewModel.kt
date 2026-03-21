package com.example.socialapp.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.socialapp.data.models.Event
import com.example.socialapp.utils.SampleData
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class EventsViewModel : ViewModel() {

    private val _events = MutableStateFlow(SampleData.getSampleEvents())
    val events: StateFlow<List<Event>> = _events.asStateFlow()

    private val _userEvents = MutableStateFlow<List<Event>>(emptyList())
    val userEvents: StateFlow<List<Event>> = _userEvents.asStateFlow()

    fun joinEvent(eventId: String) {
        viewModelScope.launch {
            val event = _events.value.find { it.id == eventId }
            if (event != null && !event.isFull && !_userEvents.value.contains(event)) {
                val updatedEvent = event.copy(currentParticipants = event.currentParticipants + 1)
                _events.value = _events.value.map {
                    if (it.id == eventId) updatedEvent else it
                }
                _userEvents.value = _userEvents.value + updatedEvent
            }
        }
    }

    fun leaveEvent(eventId: String) {
        viewModelScope.launch {
            val event = _userEvents.value.find { it.id == eventId }
            if (event != null) {
                val updatedEvent = event.copy(currentParticipants = event.currentParticipants - 1)
                _events.value = _events.value.map {
                    if (it.id == eventId) updatedEvent else it
                }
                _userEvents.value = _userEvents.value.filter { it.id != eventId }
            }
        }
    }
}