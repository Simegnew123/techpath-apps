package com.techpath.smsverifier

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import java.io.File

/** Lightweight SQLite store — no Room needed, keeps build simple. */
class LedgerRepository(context: Context) : SQLiteOpenHelper(context, "ledger.db", null, 1) {

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("""
            CREATE TABLE payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL, provider TEXT, direction TEXT,
                amount REAL, currency TEXT, counterparty TEXT,
                reference TEXT, order_id TEXT, status TEXT
            )
        """.trimIndent())
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {}

    fun insert(info: SmsInfo, orderId: String?, status: String) {
        val cv = ContentValues().apply {
            put("ts", java.time.Instant.now().toString())
            put("provider", info.provider)
            put("direction", info.direction)
            put("amount", info.amount)
            put("currency", info.currency)
            put("counterparty", info.counterparty)
            put("reference", info.reference)
            put("order_id", orderId)
            put("status", status)
        }
        writableDatabase.insert("payments", null, cv)
    }

    fun all(): List<Map<String, Any?>> {
        val out = mutableListOf<Map<String, Any?>>()
        readableDatabase.rawQuery("SELECT * FROM payments ORDER BY id DESC", null).use { c ->
            val names = c.columnNames
            while (c.moveToNext()) {
                out += names.associateWith { name ->
                    when {
                        c.isNull(c.getColumnIndexOrThrow(name)) -> null
                        c.getColumnIndexOrThrow(name).let { idx ->
                            c.getColumnType(idx) == c.FIELD_TYPE_FLOAT
                        } -> c.getDouble(c.getColumnIndexOrThrow(name))
                        c.getColumnIndexOrThrow(name).let { idx ->
                            c.getColumnType(idx) == c.FIELD_TYPE_INTEGER
                        } -> c.getLong(c.getColumnIndexOrThrow(name))
                        else -> c.getString(c.getColumnIndexOrThrow(name))
                    }
                }
            }
        }
        return out
    }

    /** Export to .xlsx in app storage (accessible via Android file manager / share). */
    fun exportXlsx(): File {
        val wb = org.apache.poi.xssf.usermodel.XSSFWorkbook()
        val ws = wb.createSheet("Daily Sales")
        val header = listOf("Time", "Provider", "Direction", "Amount", "Currency",
                            "Counterparty", "Reference", "Order", "Status")
        ws.createRow(0).apply {
            header.forEachIndexed { i, h -> createCell(i).setCellValue(h) }
        }
        all().forEachIndexed { i, row ->
            ws.createRow(i + 1).apply {
                listOf("ts", "provider", "direction", "amount", "currency",
                       "counterparty", "reference", "order_id", "status")
                    .forEachIndexed { j, key -> createCell(j).setCellValue(row[key]?.toString() ?: "") }
            }
        }
        val file = File(context.getExternalFilesDir(null), "sms_ledger.xlsx")
        file.outputStream().use { wb.write(it) }
        wb.close()
        return file
    }
}
