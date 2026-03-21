package com.example.social

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Modifier
import androidx.navigation.compose.rememberNavController
import com.example.social.ui.navigation.AppDrawer
import com.example.social.ui.navigation.NavGraph
import com.example.social.ui.theme.SocialAppTheme
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            SocialAppTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    val navController = rememberNavController()
                    val drawerState = androidx.compose.material3.rememberDrawerState(
                        initialValue = androidx.compose.material3.DrawerValue.Closed
                    )
                    val scope = rememberCoroutineScope()

                    androidx.compose.material3.ModalNavigationDrawer(
                        drawerState = drawerState,
                        drawerContent = {
                            AppDrawer(
                                navController = navController,
                                drawerState = drawerState,
                                scope = scope
                            )
                        }
                    ) {
                        NavGraph(
                            navController = navController,
                            drawerState = drawerState,
                            scope = scope
                        )
                    }
                }
            }
        }
    }
}