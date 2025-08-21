import matplotlib.pyplot as plt

sealedx= [0, 341, 1000]
sealedy= [84.99,85.47,85.48]

unsealedx=[0,674,1000]
unsealedy=[84.23,83.50,83.30]

#unsealed33y=[84.55,83.78,83.10,83.16,82.51,81.72,82.05]
#unsealed33x=unsealedx

plt.plot(sealedx,sealedy, marker='o')
plt.plot(unsealedx,unsealedy, marker='o', color='r')
#plt.plot(unsealedx, unsealed33y, marker='o', color='green')
plt.ylim(80,86)
plt.title('Unsealed vs Sealed QUV Aging Comparison')
plt.grid()
plt.xlabel('QUV Aging Time (hours)')
plt.ylabel('Solar Weighted Hemispherical Reflectance (%)')
plt.legend(['Sealed sample 2','Unsealed sample 41'])
#plt.show()
plt.savefig('extra_matt_plot_3')