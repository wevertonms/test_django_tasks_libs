from django.contrib import messages
from django.shortcuts import redirect, render

from core.dispatch import LIBS, dispatch
from core.models import Report


def home(request):
    if request.method == "POST":
        lib = request.POST.get("lib", "")
        if lib not in LIBS:
            messages.error(request, f"Biblioteca inválida: {lib}")
            return redirect("home")

        try:
            n = int(request.POST.get("n", "5"))
        except ValueError:
            messages.error(request, "Duração inválida.")
            return redirect("home")

        if not 0 <= n <= 3600:
            messages.error(request, "Duração deve estar entre 0 e 3600 segundos.")
            return redirect("home")

        try:
            result = dispatch(lib, n)
        except Exception as exc:
            messages.error(request, f"Falha ao enfileirar em {LIBS[lib]}: {exc}")
        else:
            messages.success(
                request, f"generate_report({n}) enfileirada em {LIBS[lib]} → {result}"
            )
        return redirect("home")

    reports = list(Report.objects.all()[:20])
    return render(
        request,
        "home.html",
        {
            "libs": LIBS.items(),
            "reports": reports,
            "running": any(r.status == Report.Status.RUNNING for r in reports),
        },
    )
