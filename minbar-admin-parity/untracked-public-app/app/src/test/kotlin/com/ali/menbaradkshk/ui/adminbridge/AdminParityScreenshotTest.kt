package com.ali.menbaradkshk.ui.adminbridge

import android.app.Application
import android.graphics.Bitmap
import android.graphics.Canvas
import android.os.Looper
import android.view.View
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.navigation.compose.rememberNavController
import com.ali.ishaqiyin_admin.data.AdminIdentity
import com.ali.ishaqiyin_admin.data.AdminSession
import com.ali.ishaqiyin_admin.data.SupportKind
import com.ali.ishaqiyin_admin.ui.AddLessonScreen
import com.ali.ishaqiyin_admin.ui.AdminLeaveConfirmDialog
import com.ali.ishaqiyin_admin.ui.AdminLoginForm
import com.ali.ishaqiyin_admin.ui.AdminsScreen
import com.ali.ishaqiyin_admin.ui.AlertsScreen
import com.ali.ishaqiyin_admin.ui.AnalyticsScreen
import com.ali.ishaqiyin_admin.ui.AuditLogScreen
import com.ali.ishaqiyin_admin.ui.DashboardScreen
import com.ali.ishaqiyin_admin.ui.FeaturedScreen
import com.ali.ishaqiyin_admin.ui.FeedbackScreen
import com.ali.ishaqiyin_admin.ui.ManageAllScreen
import com.ali.ishaqiyin_admin.ui.ManageSectionsScreen
import com.ali.ishaqiyin_admin.ui.MinbarAdminTheme
import com.ali.ishaqiyin_admin.ui.MushafakInboxScreen
import com.ali.ishaqiyin_admin.ui.NotifyScreen
import com.ali.ishaqiyin_admin.ui.OwnerReviewScreen
import com.ali.ishaqiyin_admin.ui.SubmissionsScreen
import com.ali.ishaqiyin_admin.ui.SupervisorsScreen
import com.ali.ishaqiyin_admin.ui.SupportInboxScreen
import com.ali.ishaqiyin_admin.ui.SupportThreadScreen
import com.ali.ishaqiyin_admin.ui.TranscriptIntakeScreen
import com.ali.ishaqiyin_admin.ui.TrashScreen
import com.ali.ishaqiyin_admin.ui.UpdateConfigScreen
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.concurrent.TimeUnit

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(application = Application::class, sdk = [35], qualifiers = "w411dp-h891dp-xxhdpi")
class AdminParityScreenshotTest {
    private val outDir = File("/workspace/minbar-audit-notes/admin-parity-shots/inapp")

    @Before
    fun session() {
        AdminSession.accountKey = { "screenshot-account" }
        AdminSession.readToken = { null }
        AdminSession.identity = { AdminIdentity("owner@example.test", "المالك", "") }
        AdminSession.isOwner = { true }
        AdminSession.logout = {}
        outDir.mkdirs()
        File(outDir, "_progress.log").writeText("")
    }

    @Test
    fun captureAdminScreens() {
        val only = System.getenv("PARITY_ONLY")?.split(',')?.filter { it.isNotBlank() }?.toSet()
        fun maybe(name: String, frames: Int = 3, content: @Composable () -> Unit) {
            if (only == null || name in only) capture(name, frames, content)
        }
        maybe("login") {
            Surface(color = MaterialTheme.colorScheme.background, modifier = Modifier.fillMaxSize()) {
                Box(
                    Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    AdminLoginForm(
                        loading = false,
                        error = "",
                        codeMode = false,
                        code = "",
                        onGoogleClick = {},
                        onShowCode = {},
                        onCodeChange = {},
                        onRedeemClick = {},
                    )
                }
            }
        }
        maybe("leave-confirm") { AdminLeaveConfirmDialog(onConfirm = {}, onDismiss = {}) }
        maybe("dashboard") { DashboardScreen(isOwner = true, nav = rememberNavController()) }
        maybe("notify") { NotifyScreen(onBack = {}) }
        maybe("add-lesson") { AddLessonScreen(onBack = {}) }
        maybe("manage-sections") { ManageSectionsScreen(onBack = {}) }
        maybe("manage-all") { ManageAllScreen(onBack = {}) }
        maybe("analytics") { AnalyticsScreen(onBack = {}) }
        maybe("feedback") { FeedbackScreen(onBack = {}) }
        maybe("update-config") { UpdateConfigScreen(onBack = {}) }
        maybe("mushafak-inbox") { MushafakInboxScreen(onBack = {}) }
        maybe("support-inbox") { SupportInboxScreen(onBack = {}, onOpenThread = {}) }
        maybe("support-thread") {
            SupportThreadScreen("t1", "u1", "مستخدم", SupportKind.Suggestion.key, onBack = {})
        }
        maybe("transcript-intake") { TranscriptIntakeScreen(onBack = {}) }
        maybe("trash") { TrashScreen(isOwner = true, onBack = {}) }
        maybe("audit-log") { AuditLogScreen(onBack = {}) }
        maybe("admins") { AdminsScreen(isOwner = true, onBack = {}, onOpenSupervisors = {}) }
        maybe("supervisors") { SupervisorsScreen(isOwner = true, onBack = {}) }
        maybe("owner-review") { OwnerReviewScreen(onBack = {}) }
        maybe("submissions") { SubmissionsScreen(onBack = {}) }
        maybe("alerts", frames = 2) { AlertsScreen(isOwner = true, onBack = {}) }
        maybe("featured", frames = 2) { FeaturedScreen(onBack = {}) }
    }

    private fun log(msg: String) {
        File(outDir, "_progress.log").appendText("${System.currentTimeMillis()} $msg\n")
    }

    private fun capture(name: String, frames: Int = 3, content: @Composable () -> Unit) {
        log("start $name")
        val controller = Robolectric.buildActivity(ComponentActivity::class.java).setup()
        try {
            val activity = controller.get()
            activity.setContent {
                MinbarAdminTheme {
                    CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl) {
                        Box(Modifier.fillMaxSize()) { content() }
                    }
                }
            }
            log("composed $name")
            val view = activity.window.decorView
            val w = view.resources.displayMetrics.widthPixels
            val h = view.resources.displayMetrics.heightPixels
            fun layoutView() {
                view.measure(
                    View.MeasureSpec.makeMeasureSpec(w, View.MeasureSpec.EXACTLY),
                    View.MeasureSpec.makeMeasureSpec(h, View.MeasureSpec.EXACTLY),
                )
                view.layout(0, 0, w, h)
            }
            layoutView()
            val scheduler = Robolectric.getForegroundThreadScheduler()
            repeat(frames) {
                scheduler.advanceBy(16, TimeUnit.MILLISECONDS)
                view.requestLayout()
                layoutView()
            }
            log("laid out $name")
            val bitmap = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
            view.draw(Canvas(bitmap))
            File(outDir, "$name.png").outputStream().use { bitmap.compress(Bitmap.CompressFormat.PNG, 100, it) }
            bitmap.recycle()
            log("wrote $name")
        } catch (error: Throwable) {
            File(outDir, "$name.error.txt").writeText(error.stackTraceToString())
            log("error $name ${error.javaClass.simpleName}: ${error.message}")
        } finally {
            runCatching { controller.pause().stop().destroy() }
            log("destroyed $name")
        }
    }
}
