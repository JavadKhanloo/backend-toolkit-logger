from backend_toolkit_logger import LoggingSettings


settings = LoggingSettings()

print(f"level={settings.level}")
print(f"environment={settings.environment}")
print(f"colors={settings.colors}")
print(f"console={settings.console}")
print(f"file={settings.file}")
print(f"file_max_bytes={settings.file_max_bytes}")
print(f"file_backup_count={settings.file_backup_count}")
