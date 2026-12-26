from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("progress", "0019_achievement_icon")]

    operations = [
        migrations.AddField(
            model_name="achievement",
            name="code",
            field=models.SlugField(max_length=50, null=True, verbose_name="Code"),
        ),
    ]
