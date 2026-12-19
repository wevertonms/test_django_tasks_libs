LIBS = {
    "huey": "Huey",
    "dramatiq": "Dramatiq",
    "q2": "Django-Q2",
    "tasks_db": "Django Tasks (DB)",
    "chancy": "Chancy",
    "procrastinate": "Procrastinate",
    "flexiq": "FlexiQ",
    "rq": "RQ",
}


def dispatch(lib: str, n: int) -> str:
    if lib == "huey":
        from app_huey.tasks import generate_report

        result = generate_report(n)
    elif lib == "dramatiq":
        from app_dramatiq.tasks import generate_report

        result = generate_report.send(n)
    elif lib == "q2":
        from django_q.tasks import async_task

        result = async_task("app_q2.tasks.generate_report", n)
    elif lib == "chancy":
        from app_chancy.tasks import generate_report
        from chancy_instance import chancy

        ref = chancy.sync_push(generate_report.job.with_kwargs(n=n))
        result = str(ref.identifier)
    elif lib == "procrastinate":
        from app_procrastinate.tasks import generate_report

        result = generate_report.defer(n=n)
    elif lib == "flexiq":
        from app_flexiq.tasks import generate_report
        from flexiq.contrib.django.settings import get_queue

        get_queue()
        job = generate_report.delay(n)
        result = job.id
    elif lib == "rq":
        from app_rq.tasks import generate_report

        result = generate_report.delay(n).id
    else:
        from app_tasks_db.tasks import generate_report

        result = generate_report.enqueue(n)

    return str(result)
