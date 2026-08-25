class NotificationStatus:
    PENDING = "pending"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"

    NOTIFICATION_STATUS = [
        (PENDING, "Pending"),
        (PROCESSING, "Processing"),
        (SENT, "Sent"),
        (FAILED, "Failed"),
    ]
