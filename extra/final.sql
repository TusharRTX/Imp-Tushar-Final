-- --------------------------------------------------------
-- Host:                         127.0.0.1
-- Versión del servidor:         12.1.2-MariaDB - MariaDB Server
-- SO del servidor:              Win64
-- HeidiSQL Versión:             12.14.0.7165
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

-- Volcando datos para la tabla test.auth_group: ~0 rows (aproximadamente)

-- Volcando datos para la tabla test.auth_group_permissions: ~0 rows (aproximadamente)

-- Volcando datos para la tabla test.auth_permission: ~52 rows (aproximadamente)
REPLACE INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
	(1, 'Can add log entry', 1, 'add_logentry'),
	(2, 'Can change log entry', 1, 'change_logentry'),
	(3, 'Can delete log entry', 1, 'delete_logentry'),
	(4, 'Can view log entry', 1, 'view_logentry'),
	(5, 'Can add permission', 2, 'add_permission'),
	(6, 'Can change permission', 2, 'change_permission'),
	(7, 'Can delete permission', 2, 'delete_permission'),
	(8, 'Can view permission', 2, 'view_permission'),
	(9, 'Can add group', 3, 'add_group'),
	(10, 'Can change group', 3, 'change_group'),
	(11, 'Can delete group', 3, 'delete_group'),
	(12, 'Can view group', 3, 'view_group'),
	(13, 'Can add user', 4, 'add_user'),
	(14, 'Can change user', 4, 'change_user'),
	(15, 'Can delete user', 4, 'delete_user'),
	(16, 'Can view user', 4, 'view_user'),
	(17, 'Can add content type', 5, 'add_contenttype'),
	(18, 'Can change content type', 5, 'change_contenttype'),
	(19, 'Can delete content type', 5, 'delete_contenttype'),
	(20, 'Can view content type', 5, 'view_contenttype'),
	(21, 'Can add session', 6, 'add_session'),
	(22, 'Can change session', 6, 'change_session'),
	(23, 'Can delete session', 6, 'delete_session'),
	(24, 'Can view session', 6, 'view_session'),
	(25, 'Can add bodega', 7, 'add_bodega'),
	(26, 'Can change bodega', 7, 'change_bodega'),
	(27, 'Can delete bodega', 7, 'delete_bodega'),
	(28, 'Can view bodega', 7, 'view_bodega'),
	(29, 'Can add producto', 8, 'add_producto'),
	(30, 'Can change producto', 8, 'change_producto'),
	(31, 'Can delete producto', 8, 'delete_producto'),
	(32, 'Can view producto', 8, 'view_producto'),
	(33, 'Can add inventario', 9, 'add_inventario'),
	(34, 'Can change inventario', 9, 'change_inventario'),
	(35, 'Can delete inventario', 9, 'delete_inventario'),
	(36, 'Can view inventario', 9, 'view_inventario'),
	(37, 'Can add traslado', 10, 'add_traslado'),
	(38, 'Can change traslado', 10, 'change_traslado'),
	(39, 'Can delete traslado', 10, 'delete_traslado'),
	(40, 'Can view traslado', 10, 'view_traslado'),
	(41, 'Can add venta bodega', 11, 'add_ventabodega'),
	(42, 'Can change venta bodega', 11, 'change_ventabodega'),
	(43, 'Can delete venta bodega', 11, 'delete_ventabodega'),
	(44, 'Can view venta bodega', 11, 'view_ventabodega'),
	(45, 'Can add categoria', 12, 'add_categoria'),
	(46, 'Can change categoria', 12, 'change_categoria'),
	(47, 'Can delete categoria', 12, 'delete_categoria'),
	(48, 'Can view categoria', 12, 'view_categoria'),
	(49, 'Can add producto', 13, 'add_producto'),
	(50, 'Can change producto', 13, 'change_producto'),
	(51, 'Can delete producto', 13, 'delete_producto'),
	(52, 'Can view producto', 13, 'view_producto');

-- Volcando datos para la tabla test.auth_user: ~0 rows (aproximadamente)

-- Volcando datos para la tabla test.auth_user_groups: ~0 rows (aproximadamente)

-- Volcando datos para la tabla test.auth_user_user_permissions: ~0 rows (aproximadamente)

-- Volcando datos para la tabla test.django_admin_log: ~0 rows (aproximadamente)

-- Volcando datos para la tabla test.django_content_type: ~13 rows (aproximadamente)
REPLACE INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
	(1, 'admin', 'logentry'),
	(2, 'auth', 'permission'),
	(3, 'auth', 'group'),
	(4, 'auth', 'user'),
	(5, 'contenttypes', 'contenttype'),
	(6, 'sessions', 'session'),
	(7, 'productos', 'bodega'),
	(8, 'productos', 'producto'),
	(9, 'productos', 'inventario'),
	(10, 'productos', 'traslado'),
	(11, 'productos', 'ventabodega'),
	(12, 'pdfs', 'categoria'),
	(13, 'pdfs', 'producto');

-- Volcando datos para la tabla test.django_migrations: ~26 rows (aproximadamente)
REPLACE INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
	(1, 'contenttypes', '0001_initial', '2024-12-09 18:55:18.152937'),
	(2, 'auth', '0001_initial', '2024-12-09 18:55:18.578891'),
	(3, 'admin', '0001_initial', '2024-12-09 18:55:18.660182'),
	(4, 'admin', '0002_logentry_remove_auto_add', '2024-12-09 18:55:18.672733'),
	(5, 'admin', '0003_logentry_add_action_flag_choices', '2024-12-09 18:55:18.684792'),
	(6, 'contenttypes', '0002_remove_content_type_name', '2024-12-09 18:55:18.749735'),
	(7, 'auth', '0002_alter_permission_name_max_length', '2024-12-09 18:55:18.792582'),
	(8, 'auth', '0003_alter_user_email_max_length', '2024-12-09 18:55:18.819015'),
	(9, 'auth', '0004_alter_user_username_opts', '2024-12-09 18:55:18.830669'),
	(10, 'auth', '0005_alter_user_last_login_null', '2024-12-09 18:55:18.869722'),
	(11, 'auth', '0006_require_contenttypes_0002', '2024-12-09 18:55:18.871757'),
	(12, 'auth', '0007_alter_validators_add_error_messages', '2024-12-09 18:55:18.883242'),
	(13, 'auth', '0008_alter_user_username_max_length', '2024-12-09 18:55:18.911867'),
	(14, 'auth', '0009_alter_user_last_name_max_length', '2024-12-09 18:55:18.937640'),
	(15, 'auth', '0010_alter_group_name_max_length', '2024-12-09 18:55:18.966733'),
	(16, 'auth', '0011_update_proxy_permissions', '2024-12-09 18:55:18.980304'),
	(17, 'auth', '0012_alter_user_first_name_max_length', '2024-12-09 18:55:19.009963'),
	(18, 'productos', '0001_initial', '2024-12-09 18:55:19.219848'),
	(19, 'sessions', '0001_initial', '2024-12-09 18:55:19.250875'),
	(20, 'productos', '0002_alter_producto_imagen', '2025-08-02 15:45:17.057921'),
	(21, 'productos', '0003_remove_producto_categoria_remove_producto_imagen_and_more', '2025-08-04 18:31:29.898161'),
	(22, 'productos', '0004_traslado_precio_costo', '2025-08-04 20:38:53.964614'),
	(23, 'productos', '0005_ventabodega', '2025-08-05 16:06:30.495548'),
	(24, 'productos', '0006_ventabodega_precio_costo', '2025-08-05 16:06:30.522451'),
	(25, 'productos', '0007_remove_producto_cantidad_no_distribuida', '2025-08-05 16:06:30.553701'),
	(26, 'pdfs', '0001_initial', '2026-01-03 15:46:27.757905');

-- Volcando datos para la tabla test.django_session: ~0 rows (aproximadamente)

-- Volcando datos para la tabla test.pdfs_categoria: ~4 rows (aproximadamente)
REPLACE INTO `pdfs_categoria` (`id`, `nombre`, `activa`) VALUES
	(1, 'fuente de agua', 1),
	(2, 'budha', 1),
	(3, 'buho', 1),
	(4, 'portavela', 1);

-- Volcando datos para la tabla test.pdfs_producto: ~36 rows (aproximadamente)
REPLACE INTO `pdfs_producto` (`id`, `nombre`, `codigo`, `tamaño`, `imagen`, `activo`, `categoria_id`) VALUES
	(1, 'Olla Set completo', '12345', '10x15', 'productos/2_hPmGugK.png', 1, 1),
	(2, 'Olla Set completo', '1234', '10x15', 'productos/2_hPmGugK.png', 1, 1),
	(3, 'Olla Set completo', '1234', '10x15', 'productos/2_hPmGugK.png', 1, 1),
	(4, 'Olla Set completo', '1234', '10x15', 'productos/2_hPmGugK.png', 1, 1),
	(7, 'Test', '1234', '10x15', 'productos/19_wMHey32.png', 1, 2),
	(8, 'Test', '1234', '10x15', 'productos/42.png', 1, 2),
	(9, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(10, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(11, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(12, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(13, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(14, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(15, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(16, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(17, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(18, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(19, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(20, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(21, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(22, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(23, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(24, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(25, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(26, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(27, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(28, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(29, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(30, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(31, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(32, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(33, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(34, 'ABC', '1234', '10x15', 'productos/159.png', 1, 3),
	(35, 'Rajesh', 'ABCD', '100x100', 'productos/3.png', 1, 2),
	(36, 'Rajesh', 'ABCD', '100x100', 'productos/5.png', 1, 2),
	(37, 'Olla Set completo', '1234', '10x15', 'productos/2_hPmGugK.png', 1, 1),
	(38, 'test casa', 'test casa', 'test casa', 'productos/b93wcger7qn91.jpg', 1, 1);

-- Volcando datos para la tabla test.productos_bodega: ~9 rows (aproximadamente)
REPLACE INTO `productos_bodega` (`id`, `nombre`) VALUES
	(1, 'Local'),
	(2, 'Bodega 1'),
	(3, 'Bodega 2'),
	(5, 'Bodega 3'),
	(6, 'ATB 1'),
	(7, 'ATB 2'),
	(8, 'ATB 3'),
	(9, 'ATB 3A'),
	(10, 'ATB 4');

-- Volcando datos para la tabla test.productos_inventario: ~6 rows (aproximadamente)
REPLACE INTO `productos_inventario` (`id`, `cantidad`, `bodega_id`, `producto_id`) VALUES
	(45, 33, 1, 20),
	(46, 0, 2, 20),
	(47, 59, 3, 20),
	(48, 0, 5, 20),
	(49, 2, 6, 20),
	(50, 0, 8, 20);

-- Volcando datos para la tabla test.productos_producto: ~4 rows (aproximadamente)
REPLACE INTO `productos_producto` (`id`, `codigo`, `nombre`, `precio_costo`, `cantidad_total`) VALUES
	(20, 'PND 20', 'HOLA', 200.00, 100),
	(21, 'P001', 'Producto 1', 800.00, 0),
	(22, 'P002', 'Producto 2', 1800.00, 100),
	(23, 'P003', 'Producto 3', 2700.00, 150);

-- Volcando datos para la tabla test.productos_traslado: ~4 rows (aproximadamente)
REPLACE INTO `productos_traslado` (`id`, `cantidad`, `fecha_traslado`, `bodega_destino_id`, `bodega_origen_id`, `producto_id`, `precio_costo`, `producto_codigo`, `producto_nombre`) VALUES
	(21, 1, '2025-08-02 20:46:55.552840', 6, 1, 20, 200.00, NULL, NULL),
	(22, 1, '2025-08-04 20:55:11.272549', 8, 2, 20, 200.00, NULL, NULL),
	(23, 33, '2025-08-04 20:55:37.153493', 1, 2, 20, 200.00, NULL, NULL),
	(24, 1, '2026-01-03 22:41:50.677594', 3, 1, 20, 200.00, 'PND 20', 'HOLA');

-- Volcando datos para la tabla test.productos_ventabodega: ~2 rows (aproximadamente)
REPLACE INTO `productos_ventabodega` (`id`, `cantidad`, `fecha_venta`, `bodega_id`, `producto_id`, `precio_costo`, `producto_codigo`, `producto_nombre`) VALUES
	(1, 5, '2025-08-05 16:09:12.315212', 5, 20, 200.00, 'b', 'a'),
	(4, 1, '2026-01-03 22:44:07.798748', 8, 20, 200.00, 'PND 20', 'HOLA');

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
