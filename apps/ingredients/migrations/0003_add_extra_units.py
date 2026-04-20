from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('ingredients', '0002_add_category_to_ingredient'),
    ]

    operations = [
        migrations.AlterField(
            model_name='ingredient',
            name='unit',
            field=models.CharField(
                choices=[
                    ('kg', 'kg'),
                    ('g', 'g'),
                    ('l', 'l'),
                    ('ml', 'ml'),
                    ('cup', 'cup'),
                    ('unit', 'unit'),
                    ('bag', 'bag'),
                    ('tsp', 'tsp'),
                    ('tbsp', 'tbsp'),
                    ('head', 'head'),
                    ('tin', 'tin'),
                    ('loaf', 'loaf'),
                    ('jar', 'jar'),
                    ('pack', 'pack'),
                    ('bottle', 'bottle'),
                    ('pod', 'pod'),
                ],
                max_length=10,
            ),
        ),
    ]