from .allocation_controller import (
    allocation_home,
    allocation_run,
    allocation_run_delete,
    allocation_run_detail,
)
from .analytics_controller import analytics_home
from .auth_controller import login_view, logout_view, register_view
from .calendar_controller import calendar_home
from .project_controller import (
    project_create,
    project_delete,
    project_detail,
    project_edit,
    project_list,
)
from .task_controller import (
    task_create,
    task_delete,
    task_detail,
    task_edit,
    task_list,
)
from .worker_controller import (
    worker_create,
    worker_delete,
    worker_detail,
    worker_edit,
    worker_list,
    worker_transfer,
)
