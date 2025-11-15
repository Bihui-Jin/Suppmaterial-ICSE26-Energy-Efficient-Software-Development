import sqlite3
import os
from lxml import etree
import logging
from tqdm import tqdm
from bs4 import BeautifulSoup
import unicodedata
import html

def clean_xml_string(s: str) -> str:
    # Keep tab, newline, carriage return, and any char >= 0x20.
    return ''.join(c for c in s if c in ("\t", "\n", "\r") or ord(c) >= 0x20)


ANATHOMY = {
 'Posts': {
  'Id':'INTEGER', 
  'PostTypeId':'INTEGER', # 1: Question, 2: Answer
  'AcceptedAnswerId':'INTEGER', # (only present if PostTypeId is 1)
  'ParentId':'INTEGER', # (only present if PostTypeId is 2)
  'CreationDate':'DATETIME',
  'DeletionDate': 'DATETIME',
  'Score':'INTEGER',
  'ViewCount':'INTEGER',
  'Body':'TEXT',
  'OwnerUserId':'INTEGER', # (present only if user has not been deleted) 
  'OwnerDisplayName':'TEXT',
  'LastEditorUserId':'INTEGER',
  'LastEditorDisplayName':'TEXT', #="Rich B" 
  'LastEditDate':'DATETIME', #="2009-03-05T22:28:34.823" 
  'LastActivityDate':'DATETIME', #="2009-03-11T12:51:01.480" 
  'Title':'TEXT',
  'Tags':'TEXT',
  'AnswerCount':'INTEGER',
  'CommentCount':'INTEGER',
  'FavoriteCount':'INTEGER',
  'ClosedDate': 'DATETIME',
  'CommunityOwnedDate':'DATETIME'
 },
 'Posts_org': {
  'Id':'INTEGER', 
  'PostTypeId':'INTEGER', # 1: Question, 2: Answer
  'AcceptedAnswerId':'INTEGER', # (only present if PostTypeId is 1)
  'ParentId':'INTEGER', # (only present if PostTypeId is 2)
  'CreationDate':'DATETIME',
  'DeletionDate': 'DATETIME',
  'Score':'INTEGER',
  'ViewCount':'INTEGER',
  'Body':'TEXT',
  'OwnerUserId':'INTEGER', # (present only if user has not been deleted) 
  'OwnerDisplayName':'TEXT',
  'LastEditorUserId':'INTEGER',
  'LastEditorDisplayName':'TEXT', #="Rich B" 
  'LastEditDate':'DATETIME', #="2009-03-05T22:28:34.823" 
  'LastActivityDate':'DATETIME', #="2009-03-11T12:51:01.480" 
  'Title':'TEXT',
  'Tags':'TEXT',
  'AnswerCount':'INTEGER',
  'CommentCount':'INTEGER',
  'FavoriteCount':'INTEGER',
  'ClosedDate': 'DATETIME',
  'CommunityOwnedDate':'DATETIME'
 },
 'Badges': {
  'Id':'INTEGER',
  'UserId':'INTEGER',
  'Name':'TEXT',
  'Date':'DATETIME',
  'Class':'TEXT',
  'TagBased': 'TEXT'
 },
 'Comments': {
  'Id':'INTEGER',
  'PostId':'INTEGER',
  'Score':'INTEGER',
  'Text':'TEXT',
  'CreationDate':'DATETIME',
  'UserId':'INTEGER',
  'UserDisplayName': 'TEXT'
 },
 'Votes': {
  'Id':'INTEGER',
  'PostId':'INTEGER',
  'UserId':'INTEGER',
  'VoteTypeId':'INTEGER',
           # -   0: UndoMod 
           # -   1: AcceptedByOriginator
           # -   2: UpMod
           # -   3: DownMod
           # -   4: Offensive
           # -   5: Favorite
           # -   6: Close
           # -   7: Reopen
           # -   8: BountyStart
           # -   9: BountyClose
           # -  10: Deletion
           # -  11: Undeletion
           # -  12: Spam
           # -  13: InformModerator
           # -  18: Helpful
  'CreationDate':'DATETIME',
  'BountyAmount':'INTEGER'
 },
 'Users': {
  'Id':'INTEGER',
  'Reputation':'INTEGER',
  'CreationDate':'DATETIME',
  'DisplayName':'TEXT',
  'LastAccessDate':'DATETIME',
  'WebsiteUrl':'TEXT',
  'Location':'TEXT',
#   'Age':'INTEGER',
  'AboutMe':'TEXT',
  'Views':'INTEGER',
  'UpVotes':'INTEGER',
  'DownVotes':'INTEGER',
  'EmailHash':'TEXT',
  'AccountId':'TEXT'
  },
}

import subprocess

def count_elements_grep(file_path, element_name):
    cmd = f'grep -o "<{element_name}" {file_path} | wc -l'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return int(result.stdout.strip())

def dump_files(file_names, anathomy, 
    dump_path='/so-energy/dataset/', 
    dump_database_name = 'so-dump.db',
    create_query='CREATE TABLE IF NOT EXISTS [{table}]({fields})',
    insert_query='INSERT INTO {table} ({columns}) VALUES ({values})',
    log_filename='so-parser'):

 db = sqlite3.connect(os.path.join(dump_path, dump_database_name))

 for file in file_names:
  logging.basicConfig(filename=os.path.join(dump_path, f'parser-{file}.log'),level=logging.INFO)
  print ("Opening {0}.xml".format(file))
  with open(os.path.join(dump_path, file + '.xml'), 'rb') as xml_file:
   tree = etree.iterparse(xml_file, events=('end',))
   table_name = file

   sql_create = create_query.format(
        table=table_name, 
        fields=", ".join(['{0} {1}'.format(name, type) for name, type in anathomy[table_name.split("_")[0]].items()]))
   print('Creating table {0}'.format(table_name))

   try:
    logging.info(sql_create)
    db.execute(sql_create)
   except Exception as e:
    logging.warning(e)

   print('Counting table size')
   total_rows = count_elements_grep(os.path.join(dump_path, file+ ".xml"), 'row')
#    total_rows = 59311039
   with tqdm(total=total_rows, desc="Processing XML rows", unit=" rows") as pbar:
    for event, row in tree:
        if event == 'end':
            try:
                # logging.debug(row.attrib.keys())
                keys = [key for key in anathomy[table_name.split("_")[0]]]
                if "Posts" == table_name and row.attrib.get('Body').strip():
                    ohtml = row.attrib['Body']
                    soup = BeautifulSoup(ohtml, 'html.parser')
                    # Find all <code> tags and remove their content
                    for code_tag in soup.find_all('code'):
                        code_tag.extract()

                    # Get the cleaned text
                    cleaned_text = soup.get_text()

                    # Remove extra whitespace
                    ohtml = ' '.join(cleaned_text.split())
                    # Remove any disallowed control characters
                    text = "".join(ch for ch in ohtml if unicodedata.category(ch)[0] != "C")
                    row.attrib['Body'] =  html.unescape(text)

                valid_values = [row.attrib[key] if row.attrib.get(key) else "" for key in keys]
                   
                db.execute(insert_query.format(
                    table=table_name, 
                    columns=', '.join(keys), 
                    values=('?, ' * len(valid_values)).rstrip(', ')),
                    valid_values)
            except Exception as e:
                logging.warning(e)
            finally:
                # Safely remove the element and clear memory
                parent = row.getparent()
                if parent is not None:  # Check if the parent exists
                    del parent[0]  # Remove the element from the parent
                row.clear()
        pbar.update(1)
   db.commit()
   del tree
   xml_file.close
   
if __name__ == '__main__':
 dump_files(ANATHOMY.keys(), ANATHOMY)