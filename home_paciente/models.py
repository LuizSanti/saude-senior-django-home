from django.db import models


class Usuario(models.Model):
    id_usuario = models.BigAutoField(primary_key=True)
    nome = models.CharField(max_length=150)
    email = models.CharField(max_length=150, unique=True)
    senha_hash = models.CharField(max_length=255)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    tipo_usuario = models.CharField(max_length=20)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "usuario"

    def __str__(self):
        return self.nome


class Paciente(models.Model):
    id_paciente = models.BigAutoField(primary_key=True)
    cpf = models.CharField(max_length=14, unique=True)
    data_nascimento = models.DateField()
    sexo = models.CharField(max_length=30, blank=True, null=True)
    observacoes = models.TextField(blank=True, null=True)
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.DO_NOTHING,
        db_column="id_usuario",
        related_name="pacientes",
    )

    class Meta:
        managed = False
        db_table = "paciente"

    def __str__(self):
        return self.usuario.nome


class Clinica(models.Model):
    id_clinica = models.BigAutoField(primary_key=True)
    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    logradouro = models.CharField(max_length=180, blank=True, null=True)
    numero = models.CharField(max_length=20, blank=True, null=True)
    bairro = models.CharField(max_length=100, blank=True, null=True)
    cidade = models.CharField(max_length=100, blank=True, null=True)
    uf = models.CharField(max_length=2, blank=True, null=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "clinica"

    def __str__(self):
        return self.nome

    @property
    def endereco_formatado(self):
        partes = [self.logradouro, self.numero, self.bairro, self.cidade, self.uf]
        return ", ".join(p.strip() for p in partes if p and str(p).strip())


class Especialidade(models.Model):
    id_especialidade = models.BigAutoField(primary_key=True)
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True, null=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "especialidade"

    def __str__(self):
        return self.nome


class Profissional(models.Model):
    id_profissional = models.BigAutoField(primary_key=True)
    conselho = models.CharField(max_length=20)
    registro_profissional = models.CharField(max_length=20)
    uf_registro = models.CharField(max_length=2)
    ativo = models.BooleanField(default=True)
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.DO_NOTHING,
        db_column="id_usuario",
        related_name="profissionais",
    )

    class Meta:
        managed = False
        db_table = "profissional"

    def __str__(self):
        return self.usuario.nome


class Disponibilidade(models.Model):
    id_disponibilidade = models.BigAutoField(primary_key=True)
    profissional = models.ForeignKey(
        Profissional,
        on_delete=models.DO_NOTHING,
        db_column="id_profissional",
    )
    clinica = models.ForeignKey(
        Clinica,
        on_delete=models.DO_NOTHING,
        db_column="id_clinica",
    )
    especialidade = models.ForeignKey(
        Especialidade,
        on_delete=models.DO_NOTHING,
        db_column="id_especialidade",
    )
    data = models.DateField()
    hora_inicio = models.TimeField()
    hora_fim = models.TimeField()
    ativo = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "disponibilidade"


class Agendamento(models.Model):
    id_agendamento = models.BigAutoField(primary_key=True)
    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.DO_NOTHING,
        db_column="id_paciente",
        related_name="agendamentos",
    )
    disponibilidade = models.ForeignKey(
        Disponibilidade,
        on_delete=models.DO_NOTHING,
        db_column="id_disponibilidade",
        related_name="agendamentos",
    )
    status = models.CharField(max_length=20)
    observacoes = models.TextField(blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "agendamento"
