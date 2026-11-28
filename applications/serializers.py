
from rest_framework import serializers

from .models import JobApplication


class JobApplicationSerializer(serializers.ModelSerializer):
    job_url = serializers.URLField(
        required=False,
        allow_blank=True,
        allow_null=True
    )
    class Meta:
        model = JobApplication
        fields = "__all__"
        read_only_fields = (
            "id",
            "user",
            "created_at",
            "updated_at",
        )

    def validate_salary_min(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError(
                "Minimum salary cannot be negative."
            )

        return value

    def validate_salary_max(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError(
                "Maximum salary cannot be negative."
            )

        return value

    def validate(self, attrs):
        salary_min = attrs.get(
            "salary_min",
            getattr(self.instance, "salary_min", None)
        )

        salary_max = attrs.get(
            "salary_max",
            getattr(self.instance, "salary_max", None)
        )

        if (
            salary_min is not None
            and salary_max is not None
            and salary_max < salary_min
        ):
            raise serializers.ValidationError({
                "salary_max": (
                    "Maximum salary cannot be less than minimum salary."
                )
            })

        return attrs
