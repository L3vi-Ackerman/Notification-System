from django.db import models


class TopicChoices(models.TextChoices):
    ORDER_CREATED = "order.created", "Order Created"
    ORDER_SHIPPED = "order.shipped", "Order Shipped"
    ORDER_DELIVERED = "order.delivered", "Order Delivered"

    PAYMENT_SUCCESS = "payment.success", "Payment Success"
    PAYMENT_FAILED = "payment.failed", "Payment Failed"

    ACCOUNT_SECURITY = "account.security", "Account Security"
    ACCOUNT_PASSWORD_CHANGED = "account.password_changed", "Password Changed"

    PROMOTION_NEW = "promotion.new", "New Promotion"

    SYSTEM_MAINTENANCE = "system.maintenance", "System Maintenance"
    SYSTEM_ALERT = "system.alert", "System Alert"
