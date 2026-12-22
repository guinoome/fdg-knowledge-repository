package ph.fdg.feis.mpreviewer.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.db.AttemptEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptItemEntity
import ph.fdg.feis.mpreviewer.domain.Question

/**
 * An attempt with its frozen items and the questions exactly as they were asked.
 * [currentVersions] holds each question's version in the bank today, to flag later revisions.
 */
data class AttemptView(
    val attempt: AttemptEntity,
    val items: List<AttemptItemEntity>,
    val questions: Map<String, Question>,
    val currentVersions: Map<String, Int> = emptyMap(),
) {
    fun question(item: AttemptItemEntity): Question? = questions[item.questionId]
}

sealed interface AttemptState {
    data object Loading : AttemptState
    data object Missing : AttemptState
    data class Ready(val view: AttemptView) : AttemptState
}

/**
 * Shared loading for practice, exam and results screens. Questions come from the snapshots
 * stored when the attempt began, so a content update can never change what was asked or how
 * it is scored; the attempt row and its items stream from the database, so every answer is on
 * disk before the screen shows it.
 */
open class AttemptViewModel(protected val c: AppContainer, protected val attemptId: Long) : ViewModel() {
    val bookmarks = c.study.bookmarkIds
    fun bookmark(questionId: String, on: Boolean) = viewModelScope.launch { c.study.setBookmark(questionId, on) }
    fun report(questionId: String, version: Int, reason: String, note: String) = viewModelScope.launch { c.study.report(questionId, version, reason, note) }

    private val questions = MutableStateFlow<Pair<Map<String, Question>, Map<String, Int>>?>(null)

    val state: StateFlow<AttemptState> = combine(
        c.attempts.attemptFlow(attemptId), c.attempts.itemsFlow(attemptId), questions,
    ) { attempt, items, qs ->
        when {
            qs == null -> AttemptState.Loading
            attempt == null -> AttemptState.Missing
            else -> AttemptState.Ready(AttemptView(attempt, items, qs.first, qs.second))
        }
    }.stateIn(viewModelScope, SharingStarted.Eagerly, AttemptState.Loading)

    init {
        viewModelScope.launch {
            val items = c.attempts.items(attemptId)
            val live = c.content.questions(items.map { it.questionId }).associateBy { it.id }
            val asked = items.mapNotNull { item -> (c.attempts.snapshot(item) ?: live[item.questionId])?.let { item.questionId to it } }.toMap()
            questions.value = asked to live.mapValues { it.value.contentVersion }
        }
    }
}
