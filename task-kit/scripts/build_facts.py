"""Rebuild task-kit/data/facts.csv and check every fact against its source documents.

Each value must appear (case-insensitive, ignoring ** bold markers) in every file
listed for it. Exits with status 1 if any value is missing.
Usage: python task-kit/scripts/build_facts.py
"""
import csv, os, sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
DOCS = os.path.join(DATA, "docs")
OUT = os.path.join(DATA, "facts.csv")

F = []
def f(fact, value, *files):
    F.append((fact, value, list(files)))

# ---- Company & contact
f("Company legal name", "Quillfeather Broadband Pvt. Ltd.", "faq-general.md")
f("Year founded", "2019", "faq-general.md")
f("Headquarters", "Pune, Maharashtra", "faq-general.md")
f("Network type", "FTTH", "plans-overview.md", "faq-general.md")
f("Cities served", "Pune, Bengaluru, Hyderabad, Jaipur, Kochi and Indore", "faq-general.md", "installation-new-connection.md")
f("Toll-free helpline number", "1800-555-0142", "plans-overview.md", "faq-general.md", "billing-disputes.md", "troubleshooting-no-internet.md")
f("Helpline hours", "24x7", "plans-overview.md", "faq-general.md", "troubleshooting-no-internet.md")
f("Support email", "support@quillfeather.example", "faq-general.md", "billing-disputes.md", "billing-understanding-your-bill.md")
f("Support email reply time", "within 24 hours", "faq-general.md")
f("Customer portal address", "my.quillfeather.example", "faq-general.md", "plans-add-ons.md", "billing-payment-methods.md")
f("Speed test website", "speed.quillfeather.example", "troubleshooting-speed-test-guide.md", "troubleshooting-slow-speeds.md")
f("Store opening hours", "Monday–Saturday, 10 AM–7 PM", "faq-general.md", "billing-payment-methods.md", "refunds-router-return.md")
f("Grievance Officer email", "grievance@quillfeather.example", "faq-general.md", "billing-disputes.md")
f("Grievance Officer response time", "7 business days", "faq-general.md", "billing-disputes.md")
f("Customer ID format", "QFC-XXXXX", "faq-account-and-security.md", "billing-payment-methods.md", "installation-day-checklist.md")
f("Ticket number format", "TKT-XXXXXXX", "billing-disputes.md", "refunds-cancellation-policy.md", "troubleshooting-outages-and-fault-repair.md")
f("Invoice number format", "INV-YYYYMM-XXXXX", "billing-understanding-your-bill.md")
f("Services offered besides internet", "No landline, calling or TV service", "plans-overview.md")

# ---- Plans
for name, spd, price, gst, fup, post, router, fn in [
    ("Spark 40", "40 Mbps", "₹499", "₹588.82", "1,000 GB", "5 Mbps", "QF-AC1200", "plans-spark-40.md"),
    ("Swift 100", "100 Mbps", "₹699", "₹824.82", "2,000 GB", "10 Mbps", "QF-AC1200", "plans-swift-100.md"),
    ("Surge 300", "300 Mbps", "₹999", "₹1,178.82", "3,300 GB", "20 Mbps", "QF-AX3000", "plans-surge-300.md"),
]:
    f(f"{name} download and upload speed", spd, fn, "plans-overview.md")
    f(f"{name} monthly price excluding GST", price, fn, "plans-overview.md", "faq-general.md")
    f(f"{name} monthly price including 18% GST", gst, fn, "plans-overview.md")
    f(f"{name} monthly data allowance (FUP)", fup, fn, "plans-overview.md", "troubleshooting-slow-speeds.md", "faq-technical.md")
    f(f"{name} speed after FUP limit", post, fn, "plans-overview.md", "troubleshooting-slow-speeds.md")
    f(f"{name} router model", router, fn, "plans-overview.md", "faq-technical.md")
f("Summit 1000 download and upload speed", "1 Gbps", "plans-summit-1000.md", "plans-overview.md", "faq-general.md")
f("Summit 1000 monthly price excluding GST", "₹1,799", "plans-summit-1000.md", "plans-overview.md", "faq-general.md")
f("Summit 1000 monthly price including 18% GST", "₹2,122.82", "plans-summit-1000.md", "plans-overview.md")
f("Summit 1000 monthly data allowance", "Unlimited", "plans-summit-1000.md", "plans-overview.md", "troubleshooting-slow-speeds.md")
f("Summit 1000 router model", "QF-AX3000", "plans-summit-1000.md", "plans-overview.md", "faq-technical.md")
f("Upload speed compared with download speed", "symmetric", "plans-overview.md", "faq-technical.md", "troubleshooting-speed-test-guide.md", "faq-general.md")
f("Day monthly data allowance resets", "1st of every month", "plans-overview.md")
f("QF-AC1200 Wi-Fi standard", "Wi-Fi 5", "plans-overview.md", "billing-security-deposit.md", "faq-technical.md")
f("QF-AX3000 Wi-Fi standard", "Wi-Fi 6", "plans-overview.md", "billing-security-deposit.md", "faq-technical.md")
f("Streaming pack included with Surge 300", "OTT Lite", "plans-surge-300.md", "plans-overview.md", "plans-add-ons.md")
f("Streaming pack included with Summit 1000", "OTT Max", "plans-summit-1000.md", "plans-overview.md", "plans-add-ons.md")
f("Static IP included free with", "Summit 1000", "plans-summit-1000.md", "plans-add-ons.md", "faq-technical.md")
f("Cable needed for full 1 Gbps", "Cat6", "plans-summit-1000.md", "troubleshooting-speed-test-guide.md")

# ---- Long-term
f("3-month prepaid discount", "5%", "plans-long-term-prepaid.md", "faq-billing-and-payments.md")
f("6-month prepaid discount", "10%", "plans-long-term-prepaid.md", "faq-billing-and-payments.md")
f("12-month prepaid discount", "15%", "plans-long-term-prepaid.md", "faq-billing-and-payments.md")
for name, a, b, c, fn in [
    ("Spark 40", "₹1,422.15", "₹2,694.60", "₹5,089.80", "plans-spark-40.md"),
    ("Swift 100", "₹1,992.15", "₹3,774.60", "₹7,129.80", "plans-swift-100.md"),
    ("Surge 300", "₹2,847.15", "₹5,394.60", "₹10,189.80", "plans-surge-300.md"),
    ("Summit 1000", "₹5,127.15", "₹9,714.60", "₹18,349.80", "plans-summit-1000.md"),
]:
    f(f"{name} 3-month price excluding GST", a, fn, "plans-long-term-prepaid.md")
    f(f"{name} 6-month price excluding GST", b, fn, "plans-long-term-prepaid.md")
    f(f"{name} 12-month price excluding GST", c, fn, "plans-long-term-prepaid.md")
f("Swift 100 12-month price including GST", "₹8,413.16", "plans-long-term-prepaid.md")
f("Swift 100 12-month effective monthly rate excluding GST", "₹594.15", "plans-long-term-prepaid.md", "refunds-long-term-plan-cancellation.md")
f("Installation fee waived on", "6-month and 12-month", "plans-long-term-prepaid.md", "plans-spark-40.md", "installation-new-connection.md", "faq-billing-and-payments.md")
f("Notice to switch long-term plan to monthly before renewal", "at least 7 days before the term ends", "plans-long-term-prepaid.md")
f("Downgrades allowed during a long-term term", "cannot be downgraded until the term ends", "plans-upgrades-downgrades.md")

# ---- Add-ons
f("Static IP add-on price", "₹250/month", "plans-add-ons.md", "faq-technical.md")
f("Static IP activation time", "within 1 business day", "plans-add-ons.md")
f("OTT Lite price", "₹149/month", "plans-add-ons.md", "plans-spark-40.md", "plans-swift-100.md")
f("OTT Lite number of streaming apps", "6 streaming apps", "plans-add-ons.md", "plans-surge-300.md")
f("OTT Max price", "₹299/month", "plans-add-ons.md", "plans-swift-100.md", "plans-summit-1000.md")
f("OTT Max number of streaming apps", "14 streaming apps", "plans-add-ons.md", "plans-surge-300.md", "plans-summit-1000.md")
f("Extra cost for Surge 300 to switch to OTT Max", "₹150", "plans-add-ons.md", "plans-surge-300.md")
f("Mesh Wi-Fi extender rental price", "₹99/month", "plans-add-ons.md", "troubleshooting-wifi-coverage.md")
f("Maximum mesh extenders per connection", "2", "plans-add-ons.md", "troubleshooting-wifi-coverage.md")
f("Mesh extender installation time", "within 48 hours", "troubleshooting-wifi-coverage.md")
f("Unreturned mesh extender charge", "₹1,200 + GST", "refunds-router-return.md")
f("Price of a 100 GB data top-up", "₹99", "plans-add-ons.md", "plans-spark-40.md", "troubleshooting-slow-speeds.md", "faq-technical.md", "faq-billing-and-payments.md")
f("Data top-up validity", "until the end of the current billing cycle", "plans-add-ons.md", "plans-spark-40.md", "plans-swift-100.md")
f("When add-on removal takes effect", "1st of the next billing cycle", "plans-add-ons.md")

# ---- Plan changes
f("Time for an upgrade to take effect", "within 4 hours", "plans-upgrades-downgrades.md", "plans-spark-40.md")
f("Bill line item for a mid-month upgrade", "Plan upgrade adjustment", "plans-upgrades-downgrades.md", "billing-understanding-your-bill.md")
f("Upgrade adjustment example: Spark 40 to Swift 100 on 16 November", "₹100.00", "plans-upgrades-downgrades.md")
f("Additional deposit when upgrading to a QF-AX3000 plan", "₹500", "plans-upgrades-downgrades.md", "plans-swift-100.md", "billing-security-deposit.md", "billing-understanding-your-bill.md")
f("When a downgrade takes effect", "1st of the next billing cycle", "plans-upgrades-downgrades.md")
f("Last day of month to request a downgrade or cancellation for next month", "25th", "plans-upgrades-downgrades.md", "billing-cycle-and-due-dates.md", "refunds-cancellation-policy.md")
f("Downgrades allowed per billing cycle", "one downgrade", "plans-upgrades-downgrades.md")
f("Downgrade fee", "no downgrade fee", "plans-upgrades-downgrades.md")

# ---- Billing
f("Bill generation date", "1st of every month", "billing-cycle-and-due-dates.md", "faq-billing-and-payments.md")
f("Payment due date", "15th", "billing-cycle-and-due-dates.md", "faq-billing-and-payments.md", "billing-late-payment-and-suspension.md")
f("Billing basis for monthly plans", "in advance", "billing-cycle-and-due-dates.md", "faq-billing-and-payments.md")
f("Auto-pay charge date", "5th", "billing-cycle-and-due-dates.md", "billing-autopay.md", "faq-billing-and-payments.md")
f("Auto-pay discount", "₹25", "billing-autopay.md", "faq-billing-and-payments.md", "billing-gst-and-taxes.md", "plans-long-term-prepaid.md")
f("Auto-pay SMS reminder date", "3rd", "billing-autopay.md")
f("Auto-pay retry date after a failed charge", "8th", "billing-autopay.md")
f("NACH mandate registration time", "up to 5 business days", "billing-autopay.md")
f("Prorated charge example: Swift 100 activated 10 June", "₹489.30", "billing-cycle-and-due-dates.md")
f("Convenience fee on payments", "No convenience fee", "billing-payment-methods.md")
f("Net banking payment reflects within", "Up to 2 hours", "billing-payment-methods.md")
f("Cheques accepted", "Cheques and demand drafts are not accepted", "billing-payment-methods.md")
f("Can technicians collect cash", "not allowed to collect cash", "billing-payment-methods.md", "installation-day-checklist.md")
f("Late payment fee", "₹100", "billing-late-payment-and-suspension.md", "faq-billing-and-payments.md", "billing-cycle-and-due-dates.md")
f("Service suspension date if unpaid", "22nd", "billing-late-payment-and-suspension.md", "faq-billing-and-payments.md", "billing-cycle-and-due-dates.md")
f("Late payment SMS reminder dates", "16th, 19th and 21st", "billing-late-payment-and-suspension.md")
f("Reconnection time after payment", "within 2 hours", "billing-late-payment-and-suspension.md", "faq-billing-and-payments.md")
f("Reconnection fee", "no reconnection fee", "billing-late-payment-and-suspension.md", "faq-billing-and-payments.md")
f("Permanent disconnection after suspension", "30 days after suspension", "billing-late-payment-and-suspension.md")
f("GST rate", "18%", "billing-gst-and-taxes.md", "plans-overview.md", "faq-general.md")
f("GST on security deposit", "not", "billing-gst-and-taxes.md")
f("GST example: Swift 100 with auto-pay discount, total", "₹795.32", "billing-gst-and-taxes.md")
f("Where to add GSTIN", "Profile > Business details", "billing-gst-and-taxes.md", "faq-billing-and-payments.md")
f("Can past invoices be reissued with a GSTIN", "Past invoices cannot be reissued", "billing-gst-and-taxes.md")
f("Invoices downloadable in app/portal", "24 months", "billing-understanding-your-bill.md", "faq-billing-and-payments.md")
f("Time to receive invoices older than 24 months", "5 business days", "billing-understanding-your-bill.md", "faq-billing-and-payments.md")
f("Billing dispute time limit", "60 days", "billing-disputes.md", "faq-billing-and-payments.md", "billing-understanding-your-bill.md")
f("Billing dispute resolution time", "10 business days", "billing-disputes.md", "faq-billing-and-payments.md", "troubleshooting-outages-and-fault-repair.md")
f("Payment deadline after a rejected dispute", "within 7 days of the decision", "billing-disputes.md")

# ---- Deposit & router return
f("QF-AC1200 security deposit", "₹1,000", "billing-security-deposit.md", "plans-overview.md", "plans-spark-40.md", "installation-new-connection.md")
f("QF-AX3000 security deposit", "₹1,500", "billing-security-deposit.md", "plans-overview.md", "plans-surge-300.md", "installation-new-connection.md")
f("QF-AC1200 replacement charge", "₹2,500 + GST", "billing-security-deposit.md", "refunds-router-return.md")
f("QF-AX3000 replacement charge", "₹3,500 + GST", "billing-security-deposit.md", "refunds-router-return.md")
f("Amount billed for unreturned QF-AC1200 after deposit kept", "₹1,500 + GST", "billing-security-deposit.md", "refunds-router-return.md")
f("Amount billed for unreturned QF-AX3000 after deposit kept", "₹2,000 + GST", "billing-security-deposit.md", "refunds-router-return.md")
f("Router return deadline after disconnection", "15 days", "refunds-router-return.md", "billing-security-deposit.md", "refunds-cancellation-policy.md")
f("Security deposit refund time", "within 21 days", "billing-security-deposit.md", "refunds-router-return.md", "refunds-cancellation-policy.md")
f("Can deposit be adjusted against monthly bills", "cannot", "billing-security-deposit.md")

# ---- Cancellation & refunds
f("Early termination fee on monthly plans", "no early termination fee", "refunds-cancellation-policy.md", "installation-relocation.md")
f("Cancellation requested on or before 25th ends on", "last day of that month", "refunds-cancellation-policy.md")
f("Cancellation requested after 25th ends on", "last day of the following month", "refunds-cancellation-policy.md")
f("Long-term plan pre-closure fee", "₹500", "refunds-long-term-plan-cancellation.md", "plans-long-term-prepaid.md", "refunds-cancellation-policy.md", "installation-relocation.md")
f("Long-term cancellation example refund including GST", "₹5,018.78", "refunds-long-term-plan-cancellation.md")
f("Long-term cancellation example refund before GST", "₹4,253.20", "refunds-long-term-plan-cancellation.md")
f("Outage length that waives the pre-closure fee", "more than 7 consecutive days", "refunds-long-term-plan-cancellation.md")
f("Refund time for UPI/card/net banking payments", "Within 7 business days", "refunds-timelines.md")
f("Refund method and time for cash payments", "Within 10 business days", "refunds-timelines.md")
f("Refund time when installation is not feasible", "within 7 business days", "refunds-cancel-before-installation.md", "refunds-timelines.md")
f("Installation fee refunded if cancelled after technician arrives", "not", "refunds-cancel-before-installation.md")
f("Are service credits paid as cash", "not", "refunds-outage-credits.md", "refunds-timelines.md", "refunds-cancellation-policy.md", "faq-billing-and-payments.md")
f("Outage length to qualify for a service credit", "more than 24 consecutive hours", "refunds-outage-credits.md", "troubleshooting-outages-and-fault-repair.md", "faq-billing-and-payments.md")
f("Service credit formula", "monthly price ÷ 30", "refunds-outage-credits.md")
f("Spark 40 service credit per full day", "₹16.63", "refunds-outage-credits.md")
f("Swift 100 service credit per full day", "₹23.30", "refunds-outage-credits.md")
f("Surge 300 service credit per full day", "₹33.30", "refunds-outage-credits.md")
f("Summit 1000 service credit per full day", "₹59.97", "refunds-outage-credits.md")
f("Service credit example: Swift 100 down 2 days 5 hours", "₹46.60", "refunds-outage-credits.md")
f("Maximum service credit per billing cycle", "one month's plan price", "refunds-outage-credits.md")
f("Scheduled maintenance window", "1 AM–5 AM", "refunds-outage-credits.md")
f("Advance notice for scheduled maintenance", "48 hours", "refunds-outage-credits.md", "troubleshooting-outages-and-fault-repair.md")

# ---- Troubleshooting
f("Wait time when restarting router", "30 seconds", "troubleshooting-restart-and-reset-router.md", "troubleshooting-no-internet.md", "faq-technical.md")
f("Router start-up time after restart", "3 minutes", "troubleshooting-restart-and-reset-router.md", "troubleshooting-no-internet.md", "faq-technical.md")
f("Hold time on reset pinhole for factory reset", "10 seconds", "troubleshooting-restart-and-reset-router.md")
f("Time for internet settings after factory reset", "10 minutes", "troubleshooting-restart-and-reset-router.md")
f("Router admin page address", "http://192.168.1.1", "troubleshooting-restart-and-reset-router.md", "faq-technical.md", "troubleshooting-change-wifi-name-password.md")
f("Router admin username", "admin", "troubleshooting-restart-and-reset-router.md", "faq-technical.md")
f("Where the default router passwords are printed", "underside", "troubleshooting-restart-and-reset-router.md", "faq-technical.md")
f("Meaning of red LOS light", "fibre signal", "troubleshooting-router-lights.md", "troubleshooting-no-internet.md", "faq-technical.md")
f("Normal state of LOS light", "Off", "troubleshooting-router-lights.md")
f("Normal PON blinking period after start-up", "5 minutes", "troubleshooting-router-lights.md", "troubleshooting-no-internet.md")
f("Meaning of blinking PWR light", "factory reset in progress", "troubleshooting-router-lights.md")
f("WPS pairing duration", "2 minutes", "troubleshooting-router-lights.md")
f("Minimum Wi-Fi password length", "8 characters", "troubleshooting-change-wifi-name-password.md")
f("Time for Wi-Fi changes from app to apply", "within 1 minute", "troubleshooting-change-wifi-name-password.md")
f("Recommended 2.4 GHz channels", "1, 6 or 11", "troubleshooting-wifi-coverage.md", "troubleshooting-frequent-disconnections.md")
f("5 GHz network name suffix", "-5G", "troubleshooting-wifi-coverage.md")
f("Minimum router height off the floor", "1 metre", "troubleshooting-wifi-coverage.md", "installation-day-checklist.md")
f("Home size that suggests a mesh extender", "1,200 sq ft", "troubleshooting-wifi-coverage.md")
f("Expected wired speed", "90%", "troubleshooting-speed-test-guide.md", "troubleshooting-slow-speeds.md", "faq-technical.md")
f("Normal Wi-Fi speed as share of plan speed", "50–70%", "troubleshooting-speed-test-guide.md", "troubleshooting-slow-speeds.md", "faq-technical.md", "plans-surge-300.md", "plans-summit-1000.md")
f("Minimum wired result on Surge 300", "270 Mbps", "troubleshooting-speed-test-guide.md")
f("Number of speed tests before raising a ticket", "3 tests", "troubleshooting-speed-test-guide.md", "troubleshooting-slow-speeds.md")
f("Router power adapter voltage", "12V", "troubleshooting-frequent-disconnections.md")
f("Disconnections per day that warrant a ticket", "more than **3 times in a day**", "troubleshooting-frequent-disconnections.md")
f("Connection history shown in app", "7-day", "troubleshooting-frequent-disconnections.md")
f("Windows command to clear DNS cache", "ipconfig /flushdns", "troubleshooting-websites-and-dns.md")
f("Area outage restoration target", "6 hours", "troubleshooting-outages-and-fault-repair.md")
f("Technician visit for individual faults", "within 24 hours", "troubleshooting-outages-and-fault-repair.md", "troubleshooting-no-internet.md", "faq-technical.md")
f("General support query resolution time", "48 hours", "troubleshooting-outages-and-fault-repair.md")
f("Technician visit hours", "8 AM and 8 PM, all 7 days", "troubleshooting-outages-and-fault-repair.md", "troubleshooting-no-internet.md", "refunds-router-return.md")
f("IPv6 support", "enabled by default", "faq-technical.md")
f("Number of LAN ports on each router", "four LAN ports", "faq-technical.md", "troubleshooting-wifi-coverage.md")

# ---- Installation
f("Installation fee", "₹1,000", "installation-new-connection.md", "plans-long-term-prepaid.md", "billing-gst-and-taxes.md")
f("Fibre cable included in installation", "50 metres", "installation-new-connection.md", "installation-day-checklist.md", "billing-gst-and-taxes.md")
f("Extra fibre cable price", "₹20 per metre", "installation-new-connection.md", "installation-day-checklist.md", "billing-gst-and-taxes.md")
f("KYC verification time", "within 24 hours", "installation-kyc-documents.md", "installation-new-connection.md", "faq-general.md")
f("Installation time after KYC verification", "within 72 hours", "installation-new-connection.md", "faq-general.md")
f("Installation visit duration", "2–3 hours", "installation-new-connection.md", "installation-day-checklist.md")
f("Minimum age of applicant or person present at installation", "18", "installation-kyc-documents.md", "installation-day-checklist.md")
f("Is PAN card valid as address proof", "No", "installation-kyc-documents.md")
f("Maximum age of utility bill for address proof", "3 months", "installation-kyc-documents.md")
f("Free technician revisit window after activation", "7 days", "installation-day-checklist.md")
f("Same-city relocation fee", "₹500 + GST", "installation-relocation.md")
f("Notice needed for relocation", "at least **7 days**", "installation-relocation.md")
f("Same-city relocation completion time", "within **5 business days**", "installation-relocation.md")
f("Installation fee when moving to another served city", "waived", "installation-relocation.md")

# ---- Account & security
f("Ownership transfer fee", "free", "faq-account-and-security.md")
f("Ownership transfer time", "3 business days", "faq-account-and-security.md")
f("Identity check used by support", "last 4 digits of your registered mobile number", "faq-account-and-security.md")
f("Things Quillfeather staff never ask for", "UPI PIN", "faq-account-and-security.md")
f("Who can receive account details", "verified account holder", "faq-account-and-security.md")

def norm(s):
    return s.replace("**", "")

missing = []
for fact, value, files in F:
    for fn in files:
        text = norm(open(os.path.join(DOCS, fn), encoding="utf-8").read())
        if norm(value).lower() not in text.lower():
            missing.append((fact, value, fn))

with open(OUT, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["fact", "value", "file"])
    for fact, value, files in F:
        w.writerow([fact, norm(value), "; ".join(files)])

sys.stdout.reconfigure(encoding="utf-8")
print(len(F), "facts")
for m in missing:
    print("MISSING:", m)
if missing:
    sys.exit(1)
