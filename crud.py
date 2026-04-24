import pandas as pd
from db import connect_db


def get_data():
    conn = connect_db()
    df = pd.read_sql("SELECT * FROM penjualan ORDER BY tanggal DESC", conn)
    conn.close()
    return df


def get_data_by_month(year, month):
    conn = connect_db()
    query = """
        SELECT * FROM penjualan 
        WHERE YEAR(tanggal) = %s AND MONTH(tanggal) = %s
        ORDER BY tanggal DESC
    """
    df = pd.read_sql(query, conn, params=(year, month))
    conn.close()
    return df


def tambah_data(nama, merk, harga, jumlah, tanggal):
    conn = connect_db()
    cursor = conn.cursor()
    query = "INSERT INTO penjualan (nama_produk, merk, harga, jumlah, tanggal) VALUES (%s,%s,%s,%s,%s)"
    cursor.execute(query, (nama, merk, harga, jumlah, tanggal))
    conn.commit()
    conn.close()


def update_data(id, nama, merk, harga, jumlah, tanggal):
    conn = connect_db()
    cursor = conn.cursor()
    query = """UPDATE penjualan 
               SET nama_produk=%s, merk=%s, harga=%s, jumlah=%s, tanggal=%s 
               WHERE id=%s"""
    cursor.execute(query, (nama, merk, harga, jumlah, tanggal, id))
    conn.commit()
    conn.close()


def delete_data(id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM penjualan WHERE id=%s", (id,))
    conn.commit()
    conn.close()
