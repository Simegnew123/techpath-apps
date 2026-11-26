package com.techpath.smsverifier

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.provider.Telephony
import android.util.Log

/** Listens for incoming SMS and auto-logs mobile-money receipts. */
class SmsReceiver : BroadcastReceiver() {

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Telephony.Sms.Intents.SMS_RECEIVED_ACTION) return
        val messages = Telephony.Sms.Intents.getMessagesFromIntent(intent) ?: return
        val body = messages.joinToString(" ") { it.messageBody ?: "" }

        val info = SmsParser.parse(body)
        if (info.provider == null) return          // not a receipt we recognise

        Log.i(TAG, "Receipt ${info.provider} ${info.direction} ${info.amount} ref=${info.reference}")

        val repo = LedgerRepository(context)
        repo.insert(info, orderId = null, status = if (info.confidence >= 80) "ok" else "low_confidence")
        // notifies MainActivity so the list refreshes
        context.sendBroadcast(Intent(ACTION_REFRESH).setPackage(context.packageName))
    }

    companion object {
        const val TAG = "SmsReceiver"
        const val ACTION_REFRESH = "com.techpath.smsverifier.REFRESH"
    }
}
