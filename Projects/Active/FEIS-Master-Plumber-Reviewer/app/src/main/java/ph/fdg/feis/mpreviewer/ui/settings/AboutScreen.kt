package ph.fdg.feis.mpreviewer.ui.settings

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import ph.fdg.feis.mpreviewer.BuildConfig
import ph.fdg.feis.mpreviewer.ui.appContainer
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle

@Composable
fun AboutScreen(onBack: () -> Unit) {
    val c = appContainer()
    val library by c.library.library.collectAsStateWithLifecycle()
    val release by c.content.latestRelease.collectAsStateWithLifecycle(initialValue = null)
    val sources by c.content.sources.collectAsStateWithLifecycle(initialValue = emptyList())
    val uri = LocalUriHandler.current
    AppScaffold(title = "About", onBack = onBack) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                InfoCard {
                    Text("Master Plumber Reviewer", style = MaterialTheme.typography.titleMedium)
                    Text("App ${BuildConfig.VERSION_NAME} \u00b7 question pack v${release?.packVersion ?: "-"} (${release?.channel ?: "-"})", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(
                        release?.disclaimer ?: "Independent study aid. Not affiliated with, endorsed by, or approved by the Professional Regulation Commission (PRC).",
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.Medium,
                    )
                }

                library?.pack?.let { l ->
                    InfoCard {
                        Text("${l.title}, version ${l.packVersion}", style = MaterialTheme.typography.titleMedium)
                        Text(l.notice, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.Medium)
                        Text(l.disclaimer, style = MaterialTheme.typography.bodyMedium)
                        Text("Each guide and calculator lists its own sources at the end.", style = MaterialTheme.typography.bodyMedium)
                    }
                }

                SectionTitle("How questions are checked")
                InfoCard {
                    Text("Every question is original practice material, written for this app. None is a past or actual board examination question.", style = MaterialTheme.typography.bodyMedium)
                    Text("Each answer cites the exact provision or textbook section it rests on, with a verbatim quote for laws and rules.", style = MaterialTheme.typography.bodyMedium)
                    Text("Review levels shown on each question:", style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
                    Text("\u2022 AI-checked: an AI assistant checked the answer against the cited source and recomputed every calculation. No licensed professional has reviewed it yet.", style = MaterialTheme.typography.bodyMedium)
                    Text("\u2022 Technically reviewed / code-checked / approved: a named human reviewer with the stated role has checked it.", style = MaterialTheme.typography.bodyMedium)
                    Text("Questions that depend on the plumbing code are held back until the authoritative edition of the code is confirmed and obtained.", style = MaterialTheme.typography.bodyMedium)
                }

                SectionTitle("Privacy")
                InfoCard {
                    Text("No account, no ads, no analytics, no tracking. Your answers, scores, bookmarks, reports, projects, prices and checklists stay on this phone.", style = MaterialTheme.typography.bodyMedium)
                    Text(
                        "The only network use is the optional daily update check: it downloads public library and question files from raw.githubusercontent.com and reads the public list of app releases from api.github.com (both GitHub). " +
                            "Like any web server, GitHub can see your IP address when it answers. Turn the daily check off in Settings if you prefer.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    Text("Phone backup may include your study history and saved records if your phone's backup is on.", style = MaterialTheme.typography.bodyMedium)
                }

                SectionTitle("Question sources")
                sources.forEach { s ->
                    InfoCard {
                        Text(s.title, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)
                        Text("${s.issuer} \u00b7 ${s.edition}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Text("Status: ${verificationLabel(s.verificationStatus)}" + (if (s.verificationNote.isNotBlank()) ". ${s.verificationNote}" else ""), style = MaterialTheme.typography.bodySmall)
                        Text("Rights: ${s.copyright}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        val url = s.url
                        if (url != null && url.startsWith("https://")) {
                            TextButton(onClick = { runCatching { uri.openUri(url) } }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Open source") }
                        }
                    }
                }

                SectionTitle("Open-source licences")
                InfoCard {
                    Text("Built with Kotlin, Jetpack Compose, Material 3 and Material icons, AndroidX Room, DataStore, Navigation and Lifecycle, and kotlinx.serialization and coroutines. All are licensed under the Apache License 2.0.", style = MaterialTheme.typography.bodyMedium)
                    TextButton(onClick = { runCatching { uri.openUri("https://www.apache.org/licenses/LICENSE-2.0") } }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Read the Apache License 2.0") }
                }
            }
        }
    }
}

private fun verificationLabel(status: String): String = when (status) {
    "verified_primary" -> "checked against the official primary text"
    "verified_secondary" -> "checked against a published secondary source"
    "locator_only" -> "cited by location only; text not reproduced"
    "not_obtained" -> "official text not yet obtained; no questions released from it"
    else -> status
}
