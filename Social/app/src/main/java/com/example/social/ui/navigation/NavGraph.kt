package com.example.socialapp.ui.navigation

import androidx.compose.material3.DrawerValue
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.rememberCoroutineScope
import androidx.navigation.NavController
import androidx.navigation.NavGraphBuilder
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.example.socialapp.ui.screens.*
import com.example.socialapp.ui.viewmodels.ChatViewModel
import com.example.socialapp.ui.viewmodels.EventsViewModel
import com.example.socialapp.ui.viewmodels.SocialViewModel
import androidx.compose.runtime.Composable
import androidx.lifecycle.viewmodel.compose.viewModel

sealed class Screen(val route: String) {
    object Profile : Screen("profile")
    object Social : Screen("social")
    object Map : Screen("map")
    object Events : Screen("events")
    object Chat : Screen("chat/{eventId}") {
        fun createRoute(eventId: String) = "chat/$eventId"
    }
}

@Composable
fun NavGraph(
    navController: NavController = rememberNavController(),
    socialViewModel: SocialViewModel = viewModel(),
    eventsViewModel: EventsViewModel = viewModel(),
    chatViewModel: ChatViewModel = viewModel()
) {
    val drawerState = rememberDrawerState(initialValue = DrawerValue.Closed)
    val scope = rememberCoroutineScope()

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