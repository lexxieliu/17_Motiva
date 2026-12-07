from django.db.models import Count, Q

from .models import CheckIn


def history_queryset(user, filters):
    checkins = CheckIn.objects.filter(owner=user).select_related("reflection")
    if filters.get("q"):
        checkins = checkins.filter(goal__icontains=filters["q"])
    if filters.get("source"):
        checkins = checkins.filter(suggestion_source=filters["source"])
    outcome = filters.get("outcome")
    if outcome == "pending":
        checkins = checkins.filter(reflection__isnull=True)
    elif outcome:
        checkins = checkins.filter(reflection__outcome=outcome)
    return checkins.order_by("-created_at", "-pk")


def history_summary(user):
    return CheckIn.objects.filter(owner=user).aggregate(
        total=Count("pk"),
        reflected=Count("reflection"),
        completed=Count("pk", filter=Q(reflection__outcome="completed")),
        ai_suggestions=Count("pk", filter=Q(suggestion_source="ai")),
    )
