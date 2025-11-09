import streamlit as st 
import pandas as pd 
import altair as alt
import numpy as np 

#IMPORT/ CLEAN THE DATA 
def load_data():
    # import the dateset
    df = pd.read_csv("aircrahesFullDataUpdated_2024 (1).csv")
    # remove all null values
    df = df.dropna()
    # remove rows with "'-" and "10" as the Country/Region
    df = df[~df.isin(["'-"]).any(axis=1)]
    df = df[~df.isin(["10"]).any(axis=1)]
    df['Casualities'] = df['Fatalities (air)'] + df['Ground']
    return df

df = load_data()


#  Application Title
st.title(" Aviation Accidents Investiagation")

# Create Filters
filters ={
    "Year": df["Year"].unique(),
    "Operator" : df["Operator"].unique(),
    "Country/Region":df["Country/Region"].unique(),
    "Location":df["Location"].unique()
}

# store user selection
selected_filters ={}

# Generate multi-select widgets dynamically
for key, options in filters.items():
    selected_filters[key] = st.sidebar.multiselect(key,options)

# Apply the filter to the full data
filtered_df = df.copy()


# Supply filter selection to the data
for key, selected_values in selected_filters.items():
    if selected_values:
        filtered_df = filtered_df[filtered_df[key].isin(selected_values)]



# Calculations for each metric
total_aircrashes = len(filtered_df)
total_aboard = df["Aboard"].sum()
total_ground = df["Ground"].sum()
Years = df["Year"].nunique()
total_fatalities =df["Fatalities (air)"].sum()
operators = df["Operator"].nunique()


# Streamlit column 
col1, col2, col3, = st.columns(3)
with col1:
    st.metric("Total Aircrashes",total_aircrashes)

with col2:
    st.metric("Total Aboard",total_aboard)

with col3:
    st.metric("Total Ground",total_ground)

col4, col5, col6 = st.columns(3)
with col4:
    st.metric("No of Years",Years)
with col5:
    st.metric("Total Fatalities",total_fatalities)
with col6:
    st.metric("Total Operators",operators)


# To group the years using bins and labels
bins =[1908,1920,1932,1944,1956,1968,1980,1992,2004,2016,2024]
labels =["1908-1920","1921-1932","1933-1944","1945-1956","1957-1968","1969-1980","1981-1992","1993-2004","2005-2016","2017-2024"]
filtered_df["Year_Grouping"] = pd.cut(df.Year,bins = bins,labels = labels)
# to view the dataset to see the added column
st.write(filtered_df.head(5))
#display
st.subheader("Trend in Air casualities over the years")
year_casualities = filtered_df.groupby("Year_Grouping")["Casualities"].sum().nlargest(7).reset_index()
st.write(year_casualities)
 # plotting  the chart
chart5 =alt.Chart(year_casualities).mark_line(color='pink').encode(
    x=alt.X('Year_Grouping'),
    y=alt.Y("Casualities"),
 )
 #display the chart
st.altair_chart(chart5, use_container_width = True)



# display header 
st.subheader("Month with the most crashes in terms of fatalities and number aboard")
d1 = df.groupby("Month")["Aboard"].sum().reset_index()
d2 = df.groupby("Month")["Fatalities (air)"].sum().reset_index()
merged_data = pd.merge(d1,d2,on = "Month")

# Reshape the merged data into long format
data4 = merged_data.melt(
    id_vars='Month',
    value_vars=['Aboard', 'Fatalities (air)'],
    var_name='Metric',
    value_name='Value'
)
# Grouped bar chart
chart4 = alt.Chart(data4).mark_bar(size=30).encode(
    x=alt.X('Month:N', title='Month'),
    y=alt.Y('Value:Q', title='Count'),
    color=alt.Color('Metric:N', title='Metric',scale=alt.Scale(domain=['Aboard', 'Fatalities (air)'],
                        range=['blue', 'pink'])),
    xOffset='Metric:N',  # This makes the bars appear side-by-side within each month
    tooltip=['Month', 'Metric', 'Value']
).properties(
    width=400,
    height=300
)
st.altair_chart(chart4, use_container_width=True)





# display header 
st.subheader("Operator with the most number of crashes")
# Calculate the number of crashes for each operator and diplsy the results
operator_crashes = filtered_df["Operator"].value_counts().nlargest(8).reset_index()
st.write(operator_crashes)

# Plot the chart
chart3 =alt.Chart(operator_crashes).mark_bar().encode(
    x=alt.X('Operator'),
    y=alt.Y("count"),
    color = alt.Color("count")
 )
 # display the chart
st.altair_chart(chart3, use_container_width = True)




#display header
st.subheader("Country with the most crashes")
# calculate country with the most crash
most_crashes = filtered_df["Country/Region"].value_counts().nlargest(6).reset_index()
#display the result
st.write(most_crashes)
# Convert to DataFrame for Altair
crash_df = most_crashes.reset_index()
crash_df.columns = ['SN','Country', 'Crashes']
# Create pie chart
pie_chart = alt.Chart(crash_df).mark_arc().encode(
    theta=alt.Theta(field="Crashes", type="quantitative"),
    color=alt.Color(field="Country", type="nominal"),
    tooltip=["Country", "Crashes"]
).properties(
    width=400,
    height=400,
    title="Countries with Most Crashes"
)
# Display chart
st.altair_chart(pie_chart)


#  Display subheader
st.subheader("Location with the most casualities")
# Group by location by casualities
Deadliest_location=filtered_df.groupby("Location")["Casualities"].sum().nlargest(8).reset_index()
#display results
st.write(Deadliest_location)
 # plotting  the chart
chart1 =alt.Chart(Deadliest_location).mark_bar().encode(
    x=alt.X('Casualities:Q'),
    y=alt.Y("Location:N"),
    color = alt.Color("Location:N", legend= None)
 ).properties(height = 300)
 # display the chart
st.altair_chart(chart1, use_container_width = True)


# display  subheader
st.subheader("Year Group with the most aircrashes")
df["Year_Grouping"] = pd.cut(df["Year"],bins = bins,labels = labels)
data = df["Year_Grouping"].value_counts().sort_index()
data = data.reset_index()  
data.columns = ["Year_Grouping", "Count"]
#display the table
st.write(data.head())
chart1 = alt.Chart(data).mark_bar(color = 'blue').encode(
    x = alt.X("Year_Grouping:O", title= "Years Grouping"),
    y = alt.Y("Count:Q", title = "Number of crashes for the years")
)
st.altair_chart(chart1 , use_container_width = True)




# display  subheader
st.subheader("Aircraft with the most crashes")
# Calculate the number of crashes for each aircrafts and diplsy the results
aircraft_crashes = filtered_df["Aircraft"].value_counts().nlargest(8).reset_index()
st.write(aircraft_crashes)
# Plot the chart
chart3 =alt.Chart(aircraft_crashes).mark_bar().encode(
    x=alt.X('count:Q'),
    y=alt.Y("Aircraft:N"),
    color = alt.Color("Aircraft:N", legend= None)
 ).properties(height = 300)
 # display the chart
st.altair_chart(chart3, use_container_width = True)



