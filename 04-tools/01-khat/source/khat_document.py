
"""Offline terminal documents. Never runs source markup or opens URLs."""
import csv
import io
from bisect import bisect_right

ROW_LIMIT = 100_000
COLUMN_LIMIT = 256
CELL_LIMIT = 1024
def clean(value):
    return "".join(c for c in value if c not in "\x00\x1b").replace("\r", "")

def formatted_cell(value):
    value = clean(value).replace("\n", " ↵ ").expandtabs(2)
    return value if len(value) <= CELL_LIMIT else value[:CELL_LIMIT-1]+"…"

class Lines:
    def __init__(self, rows):
        self.rows = rows
    def __len__(self):
        return len(self.rows)
    def row(self, index, visual, cells):
        role, value = self.rows[index]
        return role, visual(value)

class Table:
    def __init__(self, records, cells, head=True):
        self.rows = []
        self.widths = []
        self.head = head
        self.clipped = False
        for ri, source in enumerate(records):
            if ri == ROW_LIMIT:
                self.clipped = True
                break
            if len(source)>COLUMN_LIMIT:
                self.clipped=True
            row = tuple(map(formatted_cell,source[:COLUMN_LIMIT]))
            self.rows.append(row)
            self.widths.extend([3]*max(0,len(row)-len(self.widths)))
            for i, value in enumerate(row):
                self.widths[i]=max(self.widths[i],cells(value))
        if not self.widths:
            self.widths=[3]
    def __len__(self):
        return len(self.rows)+2+int(bool(self.head and self.rows))+int(self.clipped)
    def horizontal(self,left,bar,right):
        return left+bar.join("─"*(w+2) for w in self.widths)+right
    def row(self,index,visual,cells):
        if index==0:
            return "border",self.horizontal("╭","┬","╮")
        if self.clipped and index==len(self)-1:
            return "caption",visual("تعداد سطرها یا ستون‌ها از حد نمایش بیشتره.")
        if index==len(self)-1-int(self.clipped):
            return "border",self.horizontal("╰","┴","╯")
        if self.head and index==2 and self.rows:
            return "border",self.horizontal("├","┼","┤")
        skip=int(self.head and index>2 and bool(self.rows))
        i=index-1-skip
        values=self.rows[i]
        out=[]
        for n,width in enumerate(self.widths):
            actual=visual(values[n]) if n<len(values) else ""
            out.append(" "+actual+" "*max(0,width+1-cells(actual)))
        return ("table_head" if i==0 and self.head else "table_alt" if i%2 else "table"),"│"+"│".join(out)+"│"

class Document:
    def __init__(self, parts):
        self.parts=[]
        self.ends=[]
        for part in parts:
            if not len(part):
                continue
            self.parts.append(part)
            self.ends.append(len(part)+(self.ends[-1] if self.ends else 0))
    def __len__(self):
        return self.ends[-1] if self.ends else 0
    def row(self,index,visual,cells):
        p=bisect_right(self.ends,index)
        return self.parts[p].row(index-(self.ends[p-1] if p else 0),visual,cells)

def csv_doc(source,suffix,cells):
    try:
        table=Table(csv.reader(io.StringIO(source),delimiter="\t" if suffix==".tsv" else ","),cells)
        return Document([table])
    except csv.Error:
        return Document([Lines([("caption","این جدول قابل خواندن نیست؛ e برای ویرایش منبع.")])])
