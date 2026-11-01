from rest_framework import serializers
from .models import Interview


class InterviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = Interview
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_application(self, application):
        request = self.context.get("request")

        if request and application.user_id != request.user.id:
            raise serializers.ValidationError(
                "You cannot add an interview to another user's application."
            )

        return application