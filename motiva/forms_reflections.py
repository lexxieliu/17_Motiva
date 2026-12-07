from django import forms

from .models import Reflection


class ReflectionForm(forms.ModelForm):
    class Meta:
        model = Reflection
        fields = ("outcome", "notes")
        labels = {"outcome": "How did it go?", "notes": "Notes (optional)"}
        widgets = {
            "outcome": forms.RadioSelect,
            "notes": forms.Textarea(attrs={"rows": 3}),
        }


class HistorySearchForm(forms.Form):
    q = forms.CharField(label="Search goals", required=False, max_length=200)
    outcome = forms.ChoiceField(
        label="Outcome", required=False,
        choices=[("", "All outcomes"), ("pending", "No reflection yet"), *Reflection.Outcome.choices],
    )
    source = forms.ChoiceField(
        label="Suggestion source", required=False,
        choices=[("", "All suggestions"), ("ai", "AI"), ("rule", "Rule based")],
    )
