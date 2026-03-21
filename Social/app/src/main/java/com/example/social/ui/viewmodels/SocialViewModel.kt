package com.example.social.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.social.data.models.Comment
import com.example.social.data.models.Post
import com.example.social.data.models.News
import com.example.social.utils.SampleData
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class SocialViewModel : ViewModel() {

    private val _posts = MutableStateFlow(SampleData.getSamplePosts())
    val posts: StateFlow<List<Post>> = _posts.asStateFlow()

    private val _news = MutableStateFlow(SampleData.getSampleNews())
    val news: StateFlow<List<News>> = _news.asStateFlow()

    fun addPost(content: String, author: String) {
        viewModelScope.launch {
            val newPost = Post(
                id = System.currentTimeMillis().toString(),
                author = author,
                content = content,
                timestamp = System.currentTimeMillis()
            )
            _posts.value = listOf(newPost) + _posts.value
        }
    }

    fun addComment(postId: String, comment: Comment) {
        viewModelScope.launch {
            val updatedPosts = _posts.value.map { post ->
                if (post.id == postId) {
                    post.copy(comments = post.comments + comment)
                } else {
                    post
                }
            }
            _posts.value = updatedPosts
        }
    }

    fun likePost(postId: String) {
        viewModelScope.launch {
            val updatedPosts = _posts.value.map { post ->
                if (post.id == postId) {
                    post.copy(likes = post.likes + 1)
                } else {
                    post
                }
            }
            _posts.value = updatedPosts
        }
    }
}