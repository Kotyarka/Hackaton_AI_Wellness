package com.example.socialapp.ui.screens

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
import com.example.socialapp.data.models.Comment
import com.example.socialapp.data.models.Post
import com.example.socialapp.ui.viewmodels.SocialViewModel
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SocialScreen(
    drawerState: DrawerState,
    scope: CoroutineScope,
    socialViewModel: SocialViewModel,
    navController: NavController
) {
    var selectedTab by remember { mutableStateOf(0) }
    var showCreatePostDialog by remember { mutableStateOf(false) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Социум") },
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
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues)
        ) {
            // Табы
            TabRow(selectedTabIndex = selectedTab) {
                Tab(
                    selected = selectedTab == 0,
                    onClick = { selectedTab = 0 },
                    text = { Text("Блог") }
                )
                Tab(
                    selected = selectedTab == 1,
                    onClick = { selectedTab = 1 },
                    text = { Text("Новости") }
                )
            }

            // Контент
            when (selectedTab) {
                0 -> BlogContent(
                    socialViewModel = socialViewModel,
                    onShowCreatePost = { showCreatePostDialog = true }
                )
                1 -> NewsContent(socialViewModel = socialViewModel)
            }
        }
    }

    if (showCreatePostDialog) {
        CreatePostDialog(
            onDismiss = { showCreatePostDialog = false },
            onPostCreated = { content ->
                socialViewModel.addPost(content, "Александр")
                showCreatePostDialog = false
            }
        )
    }
}

@Composable
fun BlogContent(
    socialViewModel: SocialViewModel,
    onShowCreatePost: () -> Unit
) {
    val posts by socialViewModel.posts.collectAsState()

    Column(
        modifier = Modifier.fillMaxSize()
    ) {
        Button(
            onClick = onShowCreatePost,
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp)
        ) {
            Icon(Icons.Default.Add, contentDescription = null)
            Spacer(modifier = Modifier.width(8.dp))
            Text("Написать пост")
        }

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            items(posts) { post ->
                PostCard(
                    post = post,
                    onLike = { socialViewModel.likePost(post.id) },
                    onComment = { comment ->
                        socialViewModel.addComment(
                            post.id,
                            Comment(
                                author = "Александр",
                                content = comment
                            )
                        )
                    }
                )
            }
        }
    }
}

@Composable
fun PostCard(
    post: Post,
    onLike: () -> Unit,
    onComment: (String) -> Unit
) {
    var showCommentDialog by remember { mutableStateOf(false) }

    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        )
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = post.author,
                    style = MaterialTheme.typography.titleMedium
                )
                Text(
                    text = androidx.compose.text.buildAnnotatedString {
                        append(java.text.SimpleDateFormat("dd.MM HH:mm", java.util.Locale.getDefault())
                            .format(java.util.Date(post.timestamp)))
                    },
                    style = MaterialTheme.typography.bodySmall
                )
            }

            Spacer(modifier = Modifier.height(8.dp))

            Text(
                text = post.content,
                style = MaterialTheme.typography.bodyLarge
            )

            Spacer(modifier = Modifier.height(12.dp))

            Row(
                horizontalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                IconButton(onClick = onLike) {
                    Icon(
                        Icons.Default.Favorite,
                        contentDescription = "Like",
                        tint = if (post.likes > 0) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                Text(
                    text = "${post.likes}",
                    modifier = Modifier.align(Alignment.CenterVertically)
                )

                IconButton(onClick = { showCommentDialog = true }) {
                    Icon(Icons.Default.Comment, contentDescription = "Comment")
                }
                Text(
                    text = "${post.comments.size}",
                    modifier = Modifier.align(Alignment.CenterVertically)
                )
            }

            if (post.comments.isNotEmpty()) {
                Spacer(modifier = Modifier.height(12.dp))
                Divider()
                Spacer(modifier = Modifier.height(8.dp))

                post.comments.takeLast(2).forEach { comment ->
                    CommentItem(comment)
                    Spacer(modifier = Modifier.height(4.dp))
                }
            }
        }
    }

    if (showCommentDialog) {
        CommentDialog(
            onDismiss = { showCommentDialog = false },
            onComment = { comment ->
                onComment(comment)
                showCommentDialog = false
            }
        )
    }
}

@Composable
fun CommentItem(comment: com.example.socialapp.data.models.Comment) {
    Row {
        Text(
            text = comment.author,
            style = MaterialTheme.typography.labelMedium,
            color = MaterialTheme.colorScheme.primary
        )
        Spacer(modifier = Modifier.width(8.dp))
        Text(
            text = comment.content,
            style = MaterialTheme.typography.bodyMedium
        )
    }
}

@Composable
fun NewsContent(socialViewModel: SocialViewModel) {
    val news by socialViewModel.news.collectAsState()

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        items(news) { newsItem ->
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
                        text = newsItem.title,
                        style = MaterialTheme.typography.titleMedium
                    )
                    Spacer(modifier = Modifier.height(4.dp))
                    Text(
                        text = newsItem.date,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = newsItem.content,
                        style = MaterialTheme.typography.bodyMedium
                    )
                }
            }
        }
    }
}

@Composable
fun CreatePostDialog(
    onDismiss: () -> Unit,
    onPostCreated: (String) -> Unit
) {
    var content by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Новый пост") },
        text = {
            OutlinedTextField(
                value = content,
                onValueChange = { content = it },
                label = { Text("Что у вас нового?") },
                minLines = 3,
                maxLines = 5,
                modifier = Modifier.fillMaxWidth()
            )
        },
        confirmButton = {
            TextButton(
                onClick = { if (content.isNotBlank()) onPostCreated(content) },
                enabled = content.isNotBlank()
            ) {
                Text("Опубликовать")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("Отмена")
            }
        }
    )
}

@Composable
fun CommentDialog(
    onDismiss: () -> Unit,
    onComment: (String) -> Unit
) {
    var comment by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Добавить комментарий") },
        text = {
            OutlinedTextField(
                value = comment,
                onValueChange = { comment = it },
                label = { Text("Ваш комментарий") },
                minLines = 2,
                modifier = Modifier.fillMaxWidth()
            )
        },
        confirmButton = {
            TextButton(
                onClick = { if (comment.isNotBlank()) onComment(comment) },
                enabled = comment.isNotBlank()
            ) {
                Text("Отправить")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("Отмена")
            }
        }
    )
}