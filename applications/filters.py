import django_filters
from django.db.models import Q

from .models import JobApplication


class JobApplicationFilter(django_filters.FilterSet):

    # Filter by company name (partial match)
    company = django_filters.CharFilter(
        field_name="company_name",
        lookup_expr="icontains"
    )

    # Filter by location (partial match)
    location = django_filters.CharFilter(
        field_name="location",
        lookup_expr="icontains"
    )

    # Filter by application date range
    date_from = django_filters.DateFilter(
        field_name="applied_date",
        lookup_expr="gte"
    )

    date_to = django_filters.DateFilter(
        field_name="applied_date",
        lookup_expr="lte"
    )

    # Filter applications whose salary range overlaps
    # the requested minimum salary.
    min_salary = django_filters.NumberFilter(
        method="filter_min_salary"
    )

    # Filter applications whose salary range overlaps
    # the requested maximum salary.
    max_salary = django_filters.NumberFilter(
        method="filter_max_salary"
    )

    class Meta:
        model = JobApplication
        fields = [
            "status",
            "employment_type",
            "work_mode",
        ]

    def filter_min_salary(self, queryset, name, value):
        return queryset.filter(
            Q(salary_max__gte=value)
            | Q(
                salary_max__isnull=True,
                salary_min__gte=value
            )
        )

    def filter_max_salary(self, queryset, name, value):
        return queryset.filter(
            Q(salary_min__lte=value)
            | Q(
                salary_min__isnull=True,
                salary_max__lte=value
            )
        )