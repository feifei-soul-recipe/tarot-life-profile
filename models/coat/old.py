"""換大衣之前的那個人：圍巾、帽子、頭髮、兩隻手、褲子、提袋，拿來當會擋光的東西，圍巾和手也從這裡接過去
python old.py 舊的man.json bag.json → old.pkl"""
import sys, pickle, loadm
pickle.dump({**loadm.load(sys.argv[1]), **loadm.load(sys.argv[2])}, open('old.pkl', 'wb'))
