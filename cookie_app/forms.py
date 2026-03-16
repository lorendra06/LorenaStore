from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django import forms

# Use the custom User model defined in settings.AUTH_USER_MODEL
User = get_user_model()


class RegisterForm(UserCreationForm):
    """
    Registration form based on the custom User model.

    Extends Django's built-in UserCreationForm to include an email
    field and applies Bootstrap's 'form-control' CSS class to all
    fields for consistent styling.
    """

    # Email is required and not included by default in UserCreationForm
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your email",
            }
        ),
    )

    class Meta(UserCreationForm.Meta):
        # Bind the form to the custom User model
        model = User
        # Fields rendered in this exact order in the template
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        """
        Apply 'form-control' CSS class to every field widget.

        Ensures all inputs share the same Bootstrap styling without
        having to set the attribute on each field individually.
        """
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({"class": "form-control"})

    def save(self, commit=True):
        """
        Save the user instance with the validated email address.

        Calls the parent save with commit=False to obtain an unsaved
        instance, sets the email from cleaned data, then saves to the
        database only if commit=True.
        """
        # Get the unsaved user instance from the parent form
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
