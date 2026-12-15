"""Composition-chirp beta synthesis/readout. Baseline follows recovered chirp/chords.py.
The older Ghost Chirp message-49 extract uses a distinct n/N offset; see README.
"""
from __future__ import annotations
import numpy as np
C_M_S=299_792_458.0
SQ_FT_PER_ACRE=43_560.0
M_PER_FT=0.3048
CHORD_CATALOGUE={
 "Petrushka":(0,1,4,6,7,10),"Augurs":(3,4,7,8,10,11),
 "Tristan":(3,5,8,11),"Mystic":(0,2,5,6,9,10),
 "AccordResonance":(0,4,6,7,8,10),"WholeTone":(0,2,4,6,8,10),
 "Octatonic":(0,1,3,4,6,7,9,10),"ZCell":(0,1,4,5),
 "Cluster":tuple(range(12)),"Grandmother":tuple(range(12))}
GRANDMOTHER_INTERVALS=(11,2,9,4,7,6,5,8,3,10,1)
def base_chirp(n_samples:int,up:bool=True)->np.ndarray:
 if n_samples<1: raise ValueError("n_samples must be >= 1")
 n=np.arange(n_samples,dtype=np.float64)
 s=np.exp(1j*(np.pi*n*n/n_samples-np.pi*n))
 return s if up else np.conj(s)
def chord_chirp(pitch_classes:tuple[int,...],n_samples:int=512,taper:bool=False,up:bool=True)->np.ndarray:
 if n_samples<16: raise ValueError("n_samples must be >= 16")
 if not pitch_classes or any(not 0<=int(pc)<12 for pc in pitch_classes):
  raise ValueError("pitch_classes must be a non-empty set of integers 0..11")
 n=np.arange(n_samples,dtype=np.float64); base=base_chirp(n_samples,up)
 out=np.zeros(n_samples,dtype=np.complex128)
 for i,pc in enumerate(pitch_classes):
  amp=1.0/(i+1) if taper else 1.0
  out+=amp*base*np.exp(2j*np.pi*(pc/12.0)*n)
 return out/np.sqrt(len(pitch_classes))
def readout_pitch_classes(signal:np.ndarray,count:int=6,up:bool=True)->list[dict]:
 if signal.ndim!=1 or len(signal)<16: raise ValueError("signal must be a one-dimensional array of >=16 samples")
 if not 1<=count<=len(signal): raise ValueError("count must be between 1 and signal length")
 n_samples=len(signal); d=signal*np.conj(base_chirp(n_samples,up))
 spectrum=np.abs(np.fft.fft(d)); bins=np.argsort(spectrum)[-count:][::-1]; peaks=[]
 for k in bins:
  y0,y1,y2=spectrum[(k-1)%n_samples],spectrum[k],spectrum[(k+1)%n_samples]
  den=y0-2*y1+y2; delta=0.5*(y0-y2)/den if abs(den)>1e-12 else 0.0
  peaks.append({"bin":int(k),"semitone":float(((k+delta)/n_samples*12.0)%12.0),"magnitude":float(y1)})
 return peaks
def matched_peak_errors(expected:tuple[int,...],peaks:list[dict])->list[float]:
 """One-to-one greedy circular assignment; a peak cannot satisfy two tones."""
 if len(peaks)<len(expected): return [float("inf")]*len(expected)
 pairs=[]
 for i,e in enumerate(expected):
  for j,p in enumerate(peaks):
   err=abs(((float(p["semitone"])-e+6.0)%12.0)-6.0); pairs.append((err,i,j))
 out=[None]*len(expected); used_i=set(); used_j=set()
 for err,i,j in sorted(pairs):
  if i not in used_i and j not in used_j:
   out[i]=err; used_i.add(i); used_j.add(j)
   if len(used_i)==len(expected): break
 return out
def verify_grandmother_intervals(intervals:tuple[int,...]=GRANDMOTHER_INTERVALS)->bool:
 if len(intervals)!=11 or any(not 1<=int(iv)<=11 for iv in intervals): return False
 pcs=[0]
 for iv in intervals: pcs.append((pcs[-1]+iv)%12)
 return set(pcs)==set(range(12))
def acre_length_harmonics(n_max:int=5)->dict:
 if n_max<1: raise ValueError("n_max must be >= 1")
 side=float(np.sqrt(SQ_FT_PER_ACRE)*M_PER_FT); f1=C_M_S/side
 return {"area_sq_ft":SQ_FT_PER_ACRE,"square_side_m":side,"fundamental_hz":f1,
 "harmonics":[{"order":n,"frequency_hz":n*f1,"wavelength_m":side/n} for n in range(1,n_max+1)],
 "one_hz_wavelength_m":C_M_S,"fundamental_to_1hz_ratio":f1,
 "model":"Ideal free-space wavelength relation using square root of one acre as a chosen geometric length; not a measured acre resonance."}
