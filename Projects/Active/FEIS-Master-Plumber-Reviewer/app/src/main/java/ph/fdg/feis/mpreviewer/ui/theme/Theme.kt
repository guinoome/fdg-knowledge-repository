package ph.fdg.feis.mpreviewer.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.sp
import ph.fdg.feis.mpreviewer.data.ThemeMode

/*
 * Design tokens (see docs/DESIGN.md). Deep teal for trust and water, a blue secondary, and
 * semantic correct/incorrect/caution colors that are always paired with an icon and a word.
 * Every text pair below meets WCAG AA (4.5:1) on its surface in its own theme.
 */
private val LightColors = lightColorScheme(
    primary = Color(0xFF0F766E),
    onPrimary = Color(0xFFFFFFFF),
    primaryContainer = Color(0xFFCCF0EA),
    onPrimaryContainer = Color(0xFF053B37),
    secondary = Color(0xFF0369A1),
    onSecondary = Color(0xFFFFFFFF),
    secondaryContainer = Color(0xFFD6ECF8),
    onSecondaryContainer = Color(0xFF07324D),
    tertiary = Color(0xFF8A4B08),
    onTertiary = Color(0xFFFFFFFF),
    tertiaryContainer = Color(0xFFFCE9CF),
    onTertiaryContainer = Color(0xFF4A2703),
    error = Color(0xFFB91C1C),
    onError = Color(0xFFFFFFFF),
    errorContainer = Color(0xFFFDE2E2),
    onErrorContainer = Color(0xFF5F0E0E),
    background = Color(0xFFF7F9FC),
    onBackground = Color(0xFF0F172A),
    surface = Color(0xFFFFFFFF),
    onSurface = Color(0xFF0F172A),
    surfaceVariant = Color(0xFFEDF1F6),
    onSurfaceVariant = Color(0xFF475569),
    surfaceContainerLowest = Color(0xFFFFFFFF),
    surfaceContainerLow = Color(0xFFF7F9FC),
    surfaceContainer = Color(0xFFF1F4F8),
    surfaceContainerHigh = Color(0xFFEAEFF4),
    surfaceContainerHighest = Color(0xFFE3E9F0),
    outline = Color(0xFF64748B),
    outlineVariant = Color(0xFFCBD5E1),
)

private val DarkColors = darkColorScheme(
    primary = Color(0xFF5ED6C6),
    onPrimary = Color(0xFF00332E),
    primaryContainer = Color(0xFF0B4F49),
    onPrimaryContainer = Color(0xFFCCF0EA),
    secondary = Color(0xFF7DC4EE),
    onSecondary = Color(0xFF00304A),
    secondaryContainer = Color(0xFF0B4A70),
    onSecondaryContainer = Color(0xFFD6ECF8),
    tertiary = Color(0xFFF5BF6B),
    onTertiary = Color(0xFF462A00),
    tertiaryContainer = Color(0xFF5E3A06),
    onTertiaryContainer = Color(0xFFFCE9CF),
    error = Color(0xFFF59A9A),
    onError = Color(0xFF5F0E0E),
    errorContainer = Color(0xFF7A1A1A),
    onErrorContainer = Color(0xFFFDE2E2),
    background = Color(0xFF0B1220),
    onBackground = Color(0xFFE5E9F0),
    surface = Color(0xFF111A2B),
    onSurface = Color(0xFFE5E9F0),
    surfaceVariant = Color(0xFF1C2638),
    onSurfaceVariant = Color(0xFFA9B4C4),
    surfaceContainerLowest = Color(0xFF0B1220),
    surfaceContainerLow = Color(0xFF111A2B),
    surfaceContainer = Color(0xFF162033),
    surfaceContainerHigh = Color(0xFF1C2638),
    surfaceContainerHighest = Color(0xFF233046),
    outline = Color(0xFF64748B),
    outlineVariant = Color(0xFF334155),
)

/** Colors Material 3 has no slot for. */
@Immutable
data class StatusColors(
    val correct: Color,
    val onCorrectContainer: Color,
    val correctContainer: Color,
    val incorrect: Color,
    val incorrectContainer: Color,
    val onIncorrectContainer: Color,
    val caution: Color,
    val cautionContainer: Color,
    val onCautionContainer: Color,
)

private val LightStatus = StatusColors(
    correct = Color(0xFF15803D), correctContainer = Color(0xFFDCF5E3), onCorrectContainer = Color(0xFF0B3D1E),
    incorrect = Color(0xFFB91C1C), incorrectContainer = Color(0xFFFDE2E2), onIncorrectContainer = Color(0xFF5F0E0E),
    caution = Color(0xFF8A4B08), cautionContainer = Color(0xFFFCE9CF), onCautionContainer = Color(0xFF4A2703),
)

private val DarkStatus = StatusColors(
    correct = Color(0xFF6EE79A), correctContainer = Color(0xFF0F3D22), onCorrectContainer = Color(0xFFDCF5E3),
    incorrect = Color(0xFFF59A9A), incorrectContainer = Color(0xFF4A1414), onIncorrectContainer = Color(0xFFFDE2E2),
    caution = Color(0xFFF5BF6B), cautionContainer = Color(0xFF4A2E05), onCautionContainer = Color(0xFFFCE9CF),
)

val LocalStatusColors = staticCompositionLocalOf { LightStatus }

private val base = Typography()

/** System sans serif (no downloaded fonts: the app is fully offline). Body text 16sp / 24sp. */
private val AppTypography = Typography(
    headlineSmall = base.headlineSmall.copy(fontWeight = FontWeight.SemiBold),
    titleLarge = base.titleLarge.copy(fontWeight = FontWeight.SemiBold),
    titleMedium = base.titleMedium.copy(fontSize = 18.sp, lineHeight = 26.sp, fontWeight = FontWeight.Medium),
    titleSmall = base.titleSmall.copy(fontWeight = FontWeight.SemiBold),
    bodyLarge = base.bodyLarge.copy(fontSize = 16.sp, lineHeight = 24.sp),
    bodyMedium = base.bodyMedium.copy(fontSize = 15.sp, lineHeight = 22.sp),
    bodySmall = base.bodySmall.copy(fontSize = 13.sp, lineHeight = 18.sp),
    labelLarge = base.labelLarge.copy(fontSize = 15.sp, fontWeight = FontWeight.SemiBold),
)

/** Countdown digits: tabular so the width does not jitter every second. */
val TimerTextStyle = TextStyle(fontSize = 22.sp, fontWeight = FontWeight.SemiBold, fontFeatureSettings = "tnum")

@Composable
fun MprTheme(themeMode: ThemeMode = ThemeMode.SYSTEM, textScale: Float = 1f, content: @Composable () -> Unit) {
    val dark = when (themeMode) {
        ThemeMode.SYSTEM -> isSystemInDarkTheme()
        ThemeMode.LIGHT -> false
        ThemeMode.DARK -> true
    }
    val colors: ColorScheme = if (dark) DarkColors else LightColors
    val density = LocalDensity.current
    // The in-app text size multiplies the system font scale, so both settings are honored.
    val scaled = Density(density.density, density.fontScale * textScale)
    CompositionLocalProvider(LocalStatusColors provides if (dark) DarkStatus else LightStatus, LocalDensity provides scaled) {
        MaterialTheme(colorScheme = colors, typography = AppTypography, content = content)
    }
}
