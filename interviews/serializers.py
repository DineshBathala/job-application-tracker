
from rest_framework import serializers

from applications.models import JobApplication
from .models import Interview


class InterviewSerializer(serializers.ModelSerializer):

    application = serializers.PrimaryKeyRelatedField(
        queryset=JobApplication.objects.none()
    )

    class Meta:
        model = Interview
        fields = "__all__"
        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        request = self.context.get("request")

        if request and request.user.is_authenticated:
            self.fields["application"].queryset = (
                JobApplication.objects.filter(
                    user=request.user
                )
            )

    def validate_application(self, application):
        request = self.context.get("request")

        if (
            request
            and application.user_id != request.user.id
        ):
            raise serializers.ValidationError(
                "You cannot add an interview to "
                "another user's application."
            )

        return application
