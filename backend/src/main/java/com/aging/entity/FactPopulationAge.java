package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 分年龄×性别人口（2010 六普，合计/城市/镇/乡村 × 年龄组 + 全国）
 */
@Data
@TableName("fact_population_age")
public class FactPopulationAge {

    /** 主键 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 行政区划代码；0=全国 */
    private Long regionAdcode;

    /** 地区名 */
    private String regionName;

    /** 数据年份（2010 六普） */
    private Integer year;

    /** 城乡：合计/城市/镇/乡村 */
    private String urbanRural;

    /** 年龄组（存 dim_age_group.age_label，另有一行"合计"表示该性别总人口） */
    private String ageGroup;

    /** 性别：合计/男/女 */
    private String gender;

    /** 人口数（人） */
    private Long population;

    /** 来源标识 */
    private String dataSource;
}