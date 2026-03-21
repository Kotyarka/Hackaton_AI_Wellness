package com.example.social.ui.navigation

import androidx.compose.material3.DrawerState
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.Composable
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import com.example.social.ui.screens.*
import com.example.social.ui.viewmodels.ChatViewModel
import com.example.social.ui.viewmodels.EventsViewModel
import com.example.social.ui.viewmodels.SocialViewModel
import kotlinx.coroutines.CoroutineScope

sealed class Screen(val route: String) {
    object Profile : Screen("profile")
    object Social : Screen("social")
    object Map : Screen("map")
    object Events : Screen("events")
    object Chat : Screen("chat/{eventId}") {
        fun createRoute(eventId: String) = "chat/$eventId"
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NavGraph(
    navController: NavHostController,
    drawerState: DrawerState,
    scope: CoroutineScope,
    socialViewModel: SocialViewModel = viewModel(),
    eventsViewModel: EventsViewModel = viewModel(),
    chatViewModel: ChatViewModel = viewModel()
) {
    NavHost(
        navController = navController,
        startDestination = Screen.Profile.route
    ) {
        composable(Screen.Profile.route) {
            ProfileScreen(
                drawerState = drawerState,
                scope = scope,
                navController = navController
            )
        }

        composable(Screen.Social.route) {
            SocialScreen(
                drawerState = drawerState,
                scope = scope,
                socialViewModel = socialViewModel,
                navController = navController
            )
        }

        composable(Screen.Map.route) {
            MapScreen(
                drawerState = drawerState,
                scope = scope,
                eventsViewModel = eventsViewModel,
                navController = navController
            )
        }

        composable(Screen.Events.route) {
            EventsScreen(
                drawerState = drawerState,
                scope = scope,
                eventsViewModel = eventsViewModel,
                navController = navController,
                chatViewModel = chatViewModel
            )
        }

        composable(Screen.Chat.route) { backStackEntry ->
            val eventId = backStackEntry.arguments?.getString("eventId") ?: ""
            ChatScreen(
                drawerState = drawerState,
                scope = scope,
                chatViewModel = chatViewModel,
                eventId = eventId,
                eventsViewModel = eventsViewModel,
                navController = navController
            )
        }
    }
}