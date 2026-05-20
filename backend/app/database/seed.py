"""
Seed mínimo para BinOroApp.

Ejecutar con:
    python -m app.database.seed

Qué hace:
- Si no existe ningún usuario ADMIN, crea uno desde variables de entorno.
- Si APP_ENV=development, crea usuarios de prueba.
- Si no existen categorías, crea categorías iniciales básicas.

NO CREA:
- Productos falsos
- Pedidos falsos
- Deudas falsas

Los datos reales se crean desde la API o el frontend.
"""

from app.core.config import settings
from app.core.security import get_password_hash
from app.database.connection import SessionLocal, engine
from app.database.base import Base
from app.models.user import User, UserRole
from app.models.category import Category


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        admin_count = db.query(User).filter(User.role == UserRole.ADMIN).count()

        # ── Admin inicial ─────────────────────────────────────
        if admin_count == 0:
            admin = User(
                name=settings.INITIAL_ADMIN_NAME,
                email=settings.INITIAL_ADMIN_EMAIL,
                password_hash=get_password_hash(settings.INITIAL_ADMIN_PASSWORD),
                role=UserRole.ADMIN,
                is_active=True,
            )
            db.add(admin)
            db.commit()
            print(f"[Seed] Admin creado: {admin.email}")

        else:
            print(f"[Seed] Ya existen {admin_count} admin(s). Se omite creación de admin.")

        # ── Usuarios de desarrollo ────────────────────────────
        if settings.APP_ENV == "development":
            dev_users = [
                ("andres@binoro.com", "123456", UserRole.ADMIN, "Andrés Rodríguez"),
                ("maria@binoro.com", "123456", UserRole.EMPLOYEE, "María García"),
                ("carlos@email.com", "123456", UserRole.CUSTOMER, "Carlos Méndez"),
            ]

            for email, password, role, name in dev_users:
                exists = db.query(User).filter(User.email == email).first()
                if not exists:
                    user = User(
                        name=name,
                        email=email,
                        password_hash=get_password_hash(password),
                        role=role,
                        is_active=True,
                    )
                    db.add(user)

            db.commit()
            print("[Seed] Usuarios de desarrollo verificados.")

        # ── Categorías iniciales ──────────────────────────────
        if db.query(Category).count() == 0:
            categories_data = [
                Category(name="Abarrotes", description="Productos de despensa", icon="package"),
                Category(name="Lácteos", description="Leche, queso, yogur", icon="milk"),
                Category(name="Bebidas", description="Gaseosas, jugos, agua", icon="glass-water"),
                Category(name="Snacks", description="Papas, galletas, frutos secos", icon="cookie"),
                Category(name="Higiene", description="Jabón, shampoo, papel", icon="spray-can"),
                Category(name="Cervezas", description="Cervezas nacionales e importadas", icon="beer"),
            ]
            db.add_all(categories_data)
            db.commit()
            print(f"[Seed] {len(categories_data)} categorías iniciales creadas.")
        else:
            print("[Seed] Ya existen categorías. Se omite creación.")

        # ── Resumen ───────────────────────────────────────────
        print(f"[Seed] Completado. Resumen:")
        print(f"       Usuarios: {db.query(User).count()}")
        print(f"       Categorías: {db.query(Category).count()}")
        print(f"       Productos: 0 (crear desde la API)")
        print(f"       Pedidos: 0 (crear desde la API)")
        print(f"       Deudas: 0 (crear desde la API)")

    except Exception as e:
        db.rollback()
        print(f"[Seed] Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
