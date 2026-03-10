import subprocess

# 备份数据库
def backup_database(username, password, database, backup_file):
    try:
        command = f"mysqldump -u {username} -p{password} {database} > {backup_file}"
        subprocess.run(command, shell=True, check=True)
        print(f"数据库 {database} 已成功备份到 {backup_file}")
    except subprocess.CalledProcessError as e:
        print(f"备份数据库时出错: {e}")
    except Exception as e:
        print(f"发生未知错误: {e}")

# 恢复数据库
def restore_database(username, password, database, backup_file):
    try:
        command = f"mysql -u {username} -p{password} {database} < {backup_file}"
        subprocess.run(command, shell=True, check=True)
        print(f"数据库 {database} 已成功从 {backup_file} 恢复")
    except subprocess.CalledProcessError as e:
        print(f"恢复数据库时出错: {e}")
    except Exception as e:
        print(f"发生未知错误: {e}")

if __name__ == "__main__":
    username = "root"
    password = " jiangxingyu2005"
    database = "mysql_homework"
    backup_file = "D:/Django/pp/mysql"
    print(1)
    # 备份数据库
    backup_database(username, password, database, backup_file)

    # # 恢复数据库
    # restore_database(username, password, database, backup_file)




    # mysqldump -u root -p mysql_homework > D:/Django/pp/mysql/m.bak

    #mysql -u root -p mysql_homework < D:/Django/pp/mysql/m.bak


