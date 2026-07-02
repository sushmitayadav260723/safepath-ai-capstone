
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('navigator', '0001_initial'),
    ]

    operations = [
        migrations.RenameField(
            model_name='floor',
            old_name='name',
            new_name='floor_name',
        ),
        migrations.RenameField(
            model_name='room',
            old_name='name',
            new_name='room_name',
        ),
        migrations.AddField(
            model_name='room',
            name='x_coordinate',
            field=models.IntegerField(default=0),
        ),
        migrations.AddField(
            model_name='room',
            name='y_coordinate',
            field=models.IntegerField(default=0),
        ),
        migrations.RenameField(
            model_name='connection',
            old_name='source',
            new_name='from_room',
        ),
        migrations.RenameField(
            model_name='connection',
            old_name='destination',
            new_name='to_room',
        ),
        migrations.AlterField(
            model_name='connection',
            name='from_room',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='from_connections',
                to='navigator.room'
            ),
        ),
        migrations.AlterField(
            model_name='connection',
            name='to_room',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='to_connections',
                to='navigator.room'
            ),
        ),
        migrations.AlterField(
            model_name='room',
            name='room_name',
            field=models.CharField(max_length=100, unique=True),
        ),
        migrations.AlterField(
            model_name='room',
            name='floor',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='rooms',
                to='navigator.floor'
            ),
        ),
    ]