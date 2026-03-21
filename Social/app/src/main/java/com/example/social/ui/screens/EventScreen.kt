package com.example.social.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.navigation.NavController
import com.example.social.data.models.Event
import com.example.social.ui.navigation.Screen
import com.example.social.ui.viewmodels.ChatViewModel
import com.example.social.ui.viewmodels.EventsViewModel
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.launch
import androidx.navigation.NavHostController

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EventsScreen(
    drawerState: DrawerState,
    scope: CoroutineScope,
    eventsViewModel: EventsViewModel,
    navController: NavHostController,
    chatViewModel: ChatViewModel
) {
    val userEvents by eventsViewModel.userEvents.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Мои мероприятия") },
                navigationIcon = {
                    IconButton(onClick = {
                        scope.launch { drawerState.open() }
                    }) {
                        Icon(Icons.Default.Menu, contentDescription = "Меню")
                    }
                }
            )
        }
    ) { paddingValues ->
        if (userEvents.isEmpty()) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues),
                contentAlignment = Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Icon(
                        Icons.Default.Event,
                        contentDescription = null,
                        modifier = Modifier.size(64.dp),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Spacer(modifier = Modifier.height(16.dp))
                    Text(
                        text = "Вы пока не вступили ни в одно мероприятие",
                        style = MaterialTheme.typography.bodyLarge,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    TextButton(onClick = { navController.popBackStack() }) {
                        Text("Вернуться к карте")
                    }
                }
            }
        } else {
            LazyColumn(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(paddingValues),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                items(userEvents) { event ->
                    UserEventItem(
                        event = event,
                        onLeave = { eventsViewModel.leaveEvent(event.id) },
                        onChat = {
                            navController.navigate(Screen.Chat.createRoute(event.id))
                        }
                    )
                }
            }
        }
    }
}

@Composable
fun UserEventItem(
    event: Event,
    onLeave: () -> Unit,
    onChat: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        )
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Text(
                text = event.name,
                style = MaterialTheme.typography.titleMedium
            )
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = "Создал: ${event.creator}",
                style = MaterialTheme.typography.bodyMedium
            )
            Text(
                text = "Спорт: ${event.sportType}",
                style = MaterialTheme.typography.bodyMedium
            )
            Text(
                text = "Количество: ${event.currentParticipants}/${event.maxParticipants}",
                style = MaterialTheme.typography.bodyMedium
            )
            Text(
                text = "Место: ${event.locationName}",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            Spacer(modifier = Modifier.height(12.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                OutlinedButton(
                    onClick = onLeave,
                    modifier = Modifier.weight(1f),
                    colors = ButtonDefaults.outlinedButtonColors(
                        contentColor = MaterialTheme.colorScheme.error
                    )
                ) {
                    Icon(Icons.Default.ExitToApp, contentDescription = null)
                    Spacer(modifier = Modifier.width(4.dp))
                    Text("Выйти")
                }

                Button(
                    onClick = onChat,
                    modifier = Modifier.weight(1f)
                ) {
                    Icon(Icons.Default.Chat, contentDescription = null)
                    Spacer(modifier = Modifier.width(4.dp))
                    Text("Чат мероприятия")
                }
            }
        }
    }
}