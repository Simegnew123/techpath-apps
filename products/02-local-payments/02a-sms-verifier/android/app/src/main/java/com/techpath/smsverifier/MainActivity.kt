package com.techpath.smsverifier

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat

class MainActivity : AppCompatActivity() {

    private lateinit var statusView: TextView
    private lateinit var receiver: BroadcastReceiver

    private val requestSmsPermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            statusView.text = if (granted)
                "Ready — incoming receipts will be logged automatically."
            else
                "SMS permission denied. Receipt logging is off."
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        statusView = findViewById(R.id.status)
        findViewById<Button>(R.id.btn_export).setOnClickListener { export() }
        findViewById<Button>(R.id.btn_grant).setOnClickListener {
            requestSmsPermission.launch(Manifest.permission.RECEIVE_SMS)
        }

        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECEIVE_SMS)
            != PackageManager.PERMISSION_GRANTED
        ) {
            statusView.text = "Tap 'Grant SMS access' to start logging receipts."
        } else {
            statusView.text = "Ready — incoming receipts will be logged automatically."
        }
    }

    override fun onStart() {
        super.onStart()
        receiver = object : BroadcastReceiver() {
            override fun onReceive(context: android.content.Context?, intent: Intent?) {
                if (intent?.action == SmsReceiver.ACTION_REFRESH) {
                    statusView.append("\n+1 receipt logged")
                }
            }
        }
        registerReceiver(receiver, IntentFilter(SmsReceiver.ACTION_REFRESH))
    }

    override fun onStop() {
        super.onStop()
        try { unregisterReceiver(receiver) } catch (_: Exception) {}
    }

    private fun export() {
        val file = LedgerRepository(this).exportXlsx()
        val uri = androidx.core.content.FileProvider.getUriForFile(
            this, "$packageName.fileprovider", file)
        startActivity(Intent(Intent.ACTION_SEND).apply {
            type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            putExtra(Intent.EXTRA_STREAM, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        })
    }
}
