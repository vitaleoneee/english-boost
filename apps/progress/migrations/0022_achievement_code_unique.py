from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("progress", "0021_fill_achievement_codes")]

    operations = [
        migrations.AlterField(
            model_name="achievement",
            name="code",
            field=models.SlugField(max_length=50, unique=True, verbose_name="Code"),
        ),
    ]
