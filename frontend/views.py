from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from django.utils.http import url_has_allowed_host_and_scheme

from accounts.serializers import UserRegistrationSerializer


def home(request):
    """
    Main page shown after successful login.
    """
    if not request.user.is_authenticated:
        return redirect("login")

    return render(request, "frontend/home.html")


def login_view(request):
    """
    Authenticate a user and create a Django session.
    """

    if request.user.is_authenticated:
        return redirect("home")

    next_url = request.POST.get(
        "next",
        request.GET.get("next", "")
    )

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if (
                next_url
                and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure()
                )
            ):
                return redirect(next_url)

            return redirect("home")

        messages.error(
            request,
            "Invalid username or password."
        )

    return render(
        request,
        "frontend/login.html",
        {"next": next_url}
    )


def register_view(request):
    """
    Register a new user using the existing registration serializer.
    """

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        serializer = UserRegistrationSerializer(
            data=request.POST
        )

        if serializer.is_valid():
            user = serializer.save()

            login(
                request,
                user,
                backend="django.contrib.auth.backends.ModelBackend"
            )

            messages.success(
                request,
                "Your account has been created successfully."
            )

            return redirect("home")

        for field, errors in serializer.errors.items():
            for error in errors:
                messages.error(
                    request,
                    f"{field}: {error}"
                )

    return render(request, "frontend/register.html")


@login_required
@require_POST
def logout_view(request):
    """
    Log out the current user.
    """

    logout(request)

    messages.success(
        request,
        "You have been logged out successfully."
    )

    return redirect("login")