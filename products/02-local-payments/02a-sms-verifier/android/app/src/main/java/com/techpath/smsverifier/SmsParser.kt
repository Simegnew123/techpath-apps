package com.techpath.smsverifier

/**
 * Mirrors smscore/parser.py logic (Telebirr / CBE / HelloCash / M-Pesa).
 * Pure string parsing — no I/O, runs on any thread.
 */
data class SmsInfo(
    val provider: String? = null,
    val direction: String? = null,     // credit | debit
    val amount: Double? = null,
    val currency: String? = null,
    val counterparty: String? = null,
    val reference: String? = null,
    val date: String? = null,
    val raw: String = "",
    val confidence: Int = 0,
    val missing: List<String> = emptyList()
)

object SmsParser {

    private val NUM = "([\\d,]+(?:\\.\\d{1,2})?)"
    private val REF_RE = "[A-Za-z0-9]{6,}"

    private val PROVIDERS = listOf(
        Provider(
            "Telebirr", listOf("telebirr", "telebir"),
            Regex("you have received\\s+$NUM\\s*etb.*?(?:from|by)\\s+(.+?)\\s*(?:on|at|ref|\$)", RegexOption.IGNORE_CASE),
            Regex("you have (?:paid|transferred|sent)\\s+$NUM\\s*etb.*?(?:to|for)\\s+(.+?)\\s*(?:on|at|ref|\$)", RegexOption.IGNORE_CASE),
            Regex("(?:ref(?:erence)?|txn|transaction)[:.\\s]*\\s*($REF_RE)", RegexOption.IGNORE_CASE),
            Regex("(\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}(?:\\s+\\d{1,2}:\\d{2}(?::\\d{2})?)?)", RegexOption.IGNORE_CASE),
            "ETB"
        ),
        Provider(
            "CBE", listOf("cbe birr", "c-birr", "cbebirr", "birr"),
            Regex("(?:credited|received)(?:\\s+with)?\\s+$NUM\\s*birr.*?(?:from|by)\\s+(.+?)\\s*(?:on|at|ref|txn|\$)", RegexOption.IGNORE_CASE),
            Regex("(?:debited|transferred|paid)(?:\\s+with)?\\s+$NUM\\s*birr.*?(?:to|for)\\s+(.+?)\\s*(?:on|at|ref|txn|\$)", RegexOption.IGNORE_CASE),
            Regex("(?:ref(?:erence)?|txn|transaction|no)[:.\\s]*\\s*($REF_RE)", RegexOption.IGNORE_CASE),
            Regex("(\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}(?:\\s+\\d{1,2}:\\d{2})?)", RegexOption.IGNORE_CASE),
            "ETB"
        ),
        Provider(
            "HelloCash", listOf("hellocash", "hello cash"),
            Regex("you have received\\s+$NUM\\s*(?:etb|birr).*?(?:from|by)\\s+(.+?)\\s*(?:on|at|ref|\$)", RegexOption.IGNORE_CASE),
            Regex("you have (?:paid|sent|transferred)\\s+$NUM\\s*(?:etb|birr).*?(?:to|for)\\s+(.+?)\\s*(?:on|at|ref|\$)", RegexOption.IGNORE_CASE),
            Regex("(?:ref(?:erence)?|txn)[:.\\s]*\\s*($REF_RE)", RegexOption.IGNORE_CASE),
            Regex("(\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}(?:\\s+\\d{1,2}:\\d{2})?)", RegexOption.IGNORE_CASE),
            "ETB"
        ),
        Provider(
            "M-Pesa", listOf("mpesa", "m-pesa", "pesa"),
            Regex("you have received\\s+$NUM\\s*(?:ksh|kes|tzs|etb).*?(?:from|by)\\s+(.+?)\\s*(?:on|at|ref|\$)", RegexOption.IGNORE_CASE),
            Regex("you have (?:paid|sent|transferred)\\s+$NUM\\s*(?:ksh|kes|tzs|etb).*?(?:to|for)\\s+(.+?)\\s*(?:on|at|ref|\$)", RegexOption.IGNORE_CASE),
            Regex("(?:ref(?:erence)?|txn|transaction)[:.\\s]*\\s*($REF_RE)", RegexOption.IGNORE_CASE),
            Regex("(\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4}(?:\\s+\\d{1,2}:\\d{2})?)", RegexOption.IGNORE_CASE),
            "KSH"
        )
    )

    data class Provider(
        val name: String,
        val keywords: List<String>,
        val credit: Regex,
        val debit: Regex,
        val ref: Regex,
        val date: Regex,
        val currency: String
    )

    fun parse(text: String): SmsInfo {
        val t = text.replace('\u00a0', ' ').replace(Regex("\\s+"), " ").trim()
        var provider: Provider? = null
        for (p in PROVIDERS) {
            if (p.keywords.any { t.lowercase().contains(it) }) { provider = p; break }
        }
        if (provider == null) {
            return SmsInfo(raw = text, confidence = 0,
                missing = listOf("provider", "direction", "amount", "reference", "date"))
        }

        var direction: String? = null
        var amount: Double? = null
        var counterparty: String? = null
        provider.credit.find(t)?.let { m ->
            direction = "credit"; amount = amt(m.groupValues[1]); counterparty = m.groupValues[2].trim().trimEnd('.', ',', ';', ':')
        } ?: provider.debit.find(t)?.let { m ->
            direction = "debit"; amount = amt(m.groupValues[1]); counterparty = m.groupValues[2].trim().trimEnd('.', ',', ';', ':')
        }

        val reference = provider.ref.find(t)?.groupValues?.get(1)?.trim()
        val date = provider.date.find(t)?.groupValues?.get(1)?.trim()

        val score = listOf(provider.name, direction, amount, reference, date)
            .count { it != null } * 20
        val values = listOf(provider.name, direction, amount, reference, date)
        val missing = listOf("provider", "direction", "amount", "reference", "date")
            .filterIndexed { i, _ -> values[i] == null }

        return SmsInfo(
            provider = provider.name, direction = direction, amount = amount,
            currency = provider.currency, counterparty = counterparty,
            reference = reference, date = date, raw = text,
            confidence = score.coerceAtMost(100), missing = missing
        )
    }

    private fun amt(s: String) = s.replace(",", "").toDouble()

    /** Cross-check against expected order values. */
    fun verify(
        smsText: String,
        expectedAmount: Double? = null,
        expectedReference: String? = null,
        expectedCounterparty: String? = null
    ): Verification {
        val info = parse(smsText)
        val matched = mutableListOf<String>()
        val issues = mutableListOf<String>()
        val warnings = mutableListOf<String>()

        if (info.direction != "credit") issues += "Message is not an incoming payment (credit)."
        if (info.confidence < 80 && info.missing.isNotEmpty())
            issues += "Could not fully parse the SMS (missing: ${info.missing.joinToString()}). Fake receipts usually fail here."

        if (expectedAmount != null) {
            when {
                info.amount == null -> issues += "No amount found in SMS to compare."
                kotlin.math.abs(info.amount!! - expectedAmount) < 0.01 -> matched += "amount"
                else -> issues += "Amount mismatch: SMS ${info.amount} vs expected $expectedAmount."
            }
        }
        if (expectedReference != null) {
            when {
                info.reference == null -> issues += "No transaction reference found."
                info.reference!!.uppercase() == expectedReference.uppercase() -> matched += "reference"
                else -> issues += "Reference mismatch: SMS ${info.reference} vs expected $expectedReference."
            }
        }
        if (expectedCounterparty != null) {
            val cs = info.counterparty.orEmpty()
            if (expectedCounterparty.lowercase() in cs.lowercase() || cs.lowercase() in expectedCounterparty.lowercase())
                matched += "counterparty"
            else warnings += "Counterparty \"${info.counterparty}\" does not match \"$expectedCounterparty\"."
        }
        return Verification(matched, issues, warnings, info)
    }
}

data class Verification(
    val matched: List<String>,
    val issues: List<String>,
    val warnings: List<String>,
    val sms: SmsInfo
) {
    val accepted: Boolean get() = issues.isEmpty() && matched.isNotEmpty()
}
