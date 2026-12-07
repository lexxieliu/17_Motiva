from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .forms_reflections import HistorySearchForm
from .history import history_queryset, history_summary
from .models import CheckIn


class HistoryAPIForm(HistorySearchForm):
    page = forms.IntegerField(required=False, min_value=1)
    page_size = forms.IntegerField(required=False, min_value=1, max_value=100)


@never_cache
@require_http_methods(["GET"])
def history_api(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to access your history."}, status=401)
    form = HistoryAPIForm(request.GET)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)
    filters = form.cleaned_data
    page, page_size = filters.get("page") or 1, filters.get("page_size") or 25
    checkins = history_queryset(request.user, filters)
    count = checkins.count()
    offset = (page - 1) * page_size
    results = []
    for checkin in checkins[offset:offset + page_size]:
        reflection = getattr(checkin, "reflection", None)
        results.append({
            "id": checkin.pk, "goal": checkin.goal, "barrier": checkin.barrier,
            "available_minutes": checkin.available_minutes, "next_action": checkin.next_action,
            "suggestion_source": checkin.suggestion_source, "created_at": checkin.created_at.isoformat(),
            "outcome": reflection.outcome if reflection else None,
            "notes": reflection.notes if reflection else "",
        })
    return JsonResponse({
        "count": count, "page": page, "page_size": page_size,
        "has_next": offset + page_size < count,
        "summary": history_summary(request.user), "results": results,
    })


@login_required
@require_http_methods(["GET", "POST"])
def checkin_delete(request, pk):
    checkin = get_object_or_404(CheckIn, pk=pk, owner=request.user)
    if request.method == "POST":
        checkin.delete()
        messages.success(request, "Your check-in and its reflection were deleted.")
        return redirect("history_list")
    return render(request, "motiva/checkin_confirm_delete.html", {"checkin": checkin})
