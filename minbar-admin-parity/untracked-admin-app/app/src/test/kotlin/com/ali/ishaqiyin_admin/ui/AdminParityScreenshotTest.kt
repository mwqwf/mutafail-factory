package com.ali.ishaqiyin_admin.ui

import android.app.Application
import android.graphics.Bitmap
import android.graphics.Canvas
import android.os.Looper
import android.view.View
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.navigation.compose.rememberNavController
import com.ali.ishaqiyin_admin.core.FirebaseConfig
import com.ali.ishaqiyin_admin.data.AdminSession
import com.ali.ishaqiyin_admin.data.SupportKind
import com.google.firebase.FirebaseApp
import com.google.firebase.FirebaseOptions
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.Shadows
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.util.concurrent.TimeUnit

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(application = Application::class, sdk = [35], qualifiers = "w411dp-h891dp-xxhdpi")
class AdminParityScreenshotTest {
    private val outDir = File("/workspace/minbar-audit-notes/admin-parity-shots/standalone")

    @Before
    fun out() {
        outDir.mkdirs()
        File(outDir, "_progress.log").writeText("")
        val app = RuntimeEnvironment.getApplication()
        AdminSession.init(app)
        if (FirebaseApp.getApps(app).isEmpty()) {
            FirebaseApp.initializeApp(
                app,
                FirebaseOptions.Builder()
                    .setApiKey(FirebaseConfig.API_KEY)
                    .setApplicationId(FirebaseConfig.APP_ID)
                    .setGcmSenderId(FirebaseConfig.SENDER_ID)
                    .setProjectId(FirebaseConfig.PROJECT_ID)
                    .setStorageBucket(FirebaseConfig.STORAGE_BUCKET)
                    .build(),
            )
        }
    }

    @Test
    fun captureAdminScreens() {
        val only = System.getenv("PARITY_ONLY")?.split(',')?.filter { it.isNotBlank() }?.toSet()
        fun maybe(name: String, frames: Int = 3, content: @Composable () -> Unit) {
            if (only == null || name in only) capture(name, frames, content)
        }
        maybe("login") { LoginScreen() }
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
