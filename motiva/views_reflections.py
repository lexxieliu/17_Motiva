from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms_reflections import HistorySearchForm, ReflectionForm
from .history import history_queryset, history_summary
from .models import CheckIn, Reflection


@login_required
@require_http_methods(["GET", "POST"])
def reflection_edit(request, pk):
    checkin = get_object_or_404(CheckIn, pk=pk, owner=request.user)
    reflection = Reflection.objects.filter(checkin=checkin).first()
    form = ReflectionForm(request.POST if request.method == "POST" else None, instance=reflection)
    if request.method == "POST" and form.is_valid():
        reflection = form.save(commit=False)
        reflection.checkin = checkin
        reflection.save()
        return redirect("history_list")
    return render(request, "motiva/reflection_form.html", {"checkin": checkin, "form": form})


@login_required
@require_http_methods(["GET"])
def history_list(request):
    search_form = HistorySearchForm(request.GET)
    valid = search_form.is_valid()
    filters = search_form.cleaned_data if valid else {}
    summary = history_summary(request.user)
    checkins = history_queryset(request.user, filters) if valid else CheckIn.objects.none()
    return render(
        request,
        "motiva/history_list.html",
        {"checkins": checkins, "has_checkins": summary["total"] > 0,
         "search_form": search_form, "query": filters.get("q", ""), "summary": summary},
        status=200 if valid else 400,
    )
