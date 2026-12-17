import django.db.models.deletion
from django.apps import apps as apps_reais
from django.conf import settings
from django.contrib.auth.management import create_permissions
from django.db import migrations, models

# Histórico de professores da turma (pedido do Eloi, 17/12/2026). As
# turmas que já têm professor começam o histórico com ele, desde a data de
# cadastro da turma (não há como saber trocas anteriores). A Equipe
# administrativa só consulta o histórico no Admin: ele é gravado sozinho
# por Turma.save.
EQUIPE_ADMINISTRATIVA = "Equipe administrativa"


def iniciar_historico(apps, schema_editor):
    Turma = apps.get_model("contas", "Turma")
    Historico = apps.get_model("contas", "HistoricoProfessorTurma")
    Historico.objects.bulk_create(
        Historico(turma=turma, professor_id=turma.professor_id, inicio=turma.criada_em)
        for turma in Turma.objects.filter(professor__isnull=False)
    )

    create_permissions(apps_reais.get_app_config("contas"), verbosity=0)
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    grupo, _ = Group.objects.get_or_create(name=EQUIPE_ADMINISTRATIVA)
    grupo.permissions.add(
        *Permission.objects.filter(content_type__app_label="contas", codename="view_historicoprofessorturma")
    )


class Migration(migrations.Migration):

    dependencies = [
        ("contas", "0011_alunos_pelo_admin_da_escola"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="HistoricoProfessorTurma",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("inicio", models.DateTimeField(verbose_name="Desde")),
                ("fim", models.DateTimeField(blank=True, null=True, verbose_name="Até")),
                ("alterado_por", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="+", to=settings.AUTH_USER_MODEL, verbose_name="Designado(a) por")),
                ("professor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="+", to="contas.perfil", verbose_name="Professor(a)")),
                ("turma", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="historico_professores", to="contas.turma", verbose_name="Turma")),
            ],
            options={
                "verbose_name": "Professor(a) da turma (histórico)",
                "verbose_name_plural": "Professores da turma (histórico)",
                "ordering": ["-inicio", "-pk"],
            },
        ),
        migrations.RunPython(iniciar_historico, migrations.RunPython.noop),
    ]
